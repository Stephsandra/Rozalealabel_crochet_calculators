
const form = document.querySelector('#form');
const statusEl = document.querySelector('#status');
const results = document.querySelector('#results');

let py = null;
let latest = null;
let unit = 'cm';

// Measurements that need converting when switching units.
// panel_rows is deliberately excluded because it is a row count.
const lengths = [
    'swatch_width',
    'swatch_height',
    'panel_height',
    'shoulders',
    'chest',
    'body_ease',
    'cardigan_length',
    'arm',
    'sleeve_ease',
    'sleeve_length',
    'sleeve_adjust',
    'neck',
    'neck_ease'
];

const format = (n) => Number(n.toFixed(2)).toString();

const display = (cm) => {
    const value = unit === 'inch' ? cm / 2.54 : cm;
    return `${format(value)} ${unit === 'inch' ? 'in' : 'cm'}`;
};


// --------------------------------------------------
// LOAD PYTHON
// --------------------------------------------------

async function init() {
    try {
        while (typeof loadPyodide === 'undefined') {
            await new Promise(resolve => setTimeout(resolve, 80));
        }

        py = await loadPyodide({
            indexURL: 'https://cdn.jsdelivr.net/pyodide/v0.29.3/full/'
        });

        const source = await (
            await fetch('./calculator.py')
        ).text();

        py.runPython(source);

        statusEl.textContent = 'Calculator ready';
        document.querySelector('#calculate').disabled = false;

    } catch (error) {
        statusEl.textContent =
            'Could not load calculator backend. Check internet access and reload.';

        console.error(error);
    }
}

document.querySelector('#calculate').disabled = true;
init();


// --------------------------------------------------
// UNIT SWITCHING
// --------------------------------------------------

for (const u of ['cm', 'inch']) {
    document.querySelector(`#${u}`).addEventListener('click', () => {
        if (unit === u) return;

        const factor = u === 'inch' ? 1 / 2.54 : 2.54;

        // Convert all length inputs.
        for (const key of lengths) {
            const element = form.elements[key];

            if (element && element.value !== '') {
                element.value = format(
                    Number(element.value) * factor
                );
            }
        }

        unit = u;

        // Update unit labels.
        document.querySelectorAll('.unit').forEach(element => {
            element.textContent = unit === 'inch' ? 'in' : 'cm';
        });

        // Update active unit button.
        for (const value of ['cm', 'inch']) {
            const button = document.querySelector(`#${value}`);

            button.classList.toggle('active', value === unit);
            button.setAttribute(
                'aria-pressed',
                String(value === unit)
            );
        }

        // Refresh displayed results in the selected unit.
        if (latest) {
            render(latest);
        }
    });
}


// --------------------------------------------------
// CALCULATE
// --------------------------------------------------

form.addEventListener('submit', event => {
    event.preventDefault();

    if (!py) return;

    try {
        const input = {};

        // Collect all form inputs.
        for (const element of form.querySelectorAll('input')) {
            if (element.value === '') {
                throw Error(
                    `Enter ${element.name.replaceAll('_', ' ')}`
                );
            }

            const number = Number(element.value);

            if (!Number.isFinite(number) || number < 0) {
                throw Error(`Invalid ${element.name}`);
            }

            input[element.name] =
                lengths.includes(element.name) && unit === 'inch'
                    ? number * 2.54
                    : number;
        }

        // Row counts must be whole numbers.
        if (!Number.isInteger(input.panel_rows)) {
            throw Error('Calibration panel rows must be a whole number');
        }

        if (!Number.isInteger(input.decrease_rows)) {
            throw Error('Neckline shaping rows must be a whole number');
        }

        // Send the form data to Python.
        py.globals.set(
            'input_json',
            JSON.stringify(input)
        );

        const json = py.runPython(`
import json
result_json = json.dumps(calculate(json.loads(input_json)))
result_json
        `);

        latest = JSON.parse(json);

        render(latest);

        results.hidden = false;
        statusEl.textContent = 'Calculation complete';

        results.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });

    } catch (error) {
        statusEl.textContent =
            'Please check inputs: ' + error.message;

        results.hidden = true;
    }
});


// --------------------------------------------------
// DISPLAY RESULTS
// --------------------------------------------------

function render(r) {
    const m = r.measurements;

    // Measurement cards.
    document.querySelector('#measurements').innerHTML =
        ['A', 'B', 'C', 'D', 'E']
            .map(key => `
                <div class="measure">
                    <span>Measure ${key}</span>
                    <strong>${display(m[key])}</strong>
                    <span>${
                        {
                            A: 'Body half-width',
                            B: 'Body length',
                            C: 'Sleeve half-width',
                            D: 'Sleeve length',
                            E: 'Neck half-width'
                        }[key]
                    }</span>
                </div>
            `)
            .join('');

    // Stitch and row count cards.
    const cards = [
        ['Back panel', r.back],
        ['Each front panel', r.front_each],
        ['Each sleeve panel', r.sleeve_each]
    ];

    document.querySelector('#counts').innerHTML =
        cards.map(([title, count]) => `
            <div class="count">
                <b>${title}</b>
                <strong>${count.foundation_chains} chains</strong>
                <span>
                    ${count.pattern_stitches} pattern stitches
                    · ${count.clusters} clusters
                    · ${count.rows} rows
                </span>
            </div>
        `).join('');

    // Neckline summary.
    const n = r.neckline;

    document.querySelector('#neck-summary').textContent =
        `Start with ${n.start_stitches} stitches and finish with ` +
        `${n.end_stitches} stitches (${n.end_clusters} clusters). ` +
        `Decrease ${n.total_decreases} stitches over the final ` +
        `${n.decrease_rows} rows, starting at panel row ${n.start_row}.`;

    // Individual neckline decrease rows.
    document.querySelector('#schedule').innerHTML =
        n.per_row.map((value, index) => `
            <span>
            Row ${n.start_row + index}:${value} decrease(s)  -  fpdc2tog/bpdc2tog ${value} time(s)
             </span>
        `).join('');

    // Gauge information.
    const gauge = r.gauge;

    const gaugeNotes = [];

    document.querySelector('#notes').innerHTML = [
        ...gaugeNotes,
        ...r.notes,
        `Body reference: ${m.reference}. All row and chain counts are estimates based on your gauge.`
    ].map(note => `<li>${note}</li>`).join('');
}


// --------------------------------------------------
// DOWNLOAD SUMMARY
// --------------------------------------------------

document.querySelector('#download').addEventListener('click', () => {
    if (!latest) return;

    const r = latest;
    const n = r.neckline;
    const gauge = r.gauge;

    const lines = [
        'BASKETWEAVE CARDIGAN · CUSTOM STITCH SUMMARY',
        '',
        `Units displayed: ${unit}`,
        '',

        ...['A', 'B', 'C', 'D', 'E'].map(
            key => `Measure ${key}: ${display(r.measurements[key])}`
        ),

        '',

        '',

        ...[
            ['Back panel', r.back],
            ['Each front panel', r.front_each],
            ['Each sleeve panel', r.sleeve_each]
        ].map(([label, count]) =>
            `${label}: ${count.foundation_chains} foundation chains ` +
            `(${count.pattern_stitches} pattern stitches + 2); ` +
            `${count.clusters} clusters; ${count.rows} rows`
        ),

        '',

        `Neckline: ${n.start_stitches} to ${n.end_stitches} stitches; ` +
        `${n.end_clusters} ending clusters; ` +
        `${n.total_decreases} total decreases; ` +
        `shape over ${n.decrease_rows} rows, starting row ${n.start_row}.`,

        ...n.per_row.map(
            (value, index) =>
                `Body row ${n.start_row + index}: decrease ${value} stitch(es)`
        ),

        '',
        'NOTES',
        ...r.notes,
        `Reference circumference: ${r.measurements.reference}`
    ];

    const blob = new Blob(
        [lines.join('\n') + '\n'],
        { type: 'text/plain;charset=utf-8' }
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement('a');
    link.href = url;
    link.download = 'cardigan-stitch-summary.txt';

    document.body.append(link);
    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
});


// --------------------------------------------------
// LOGO FALLBACK
// --------------------------------------------------

document.querySelector('#logo').addEventListener('error', event => {
    event.currentTarget.style.display = 'none';
});
