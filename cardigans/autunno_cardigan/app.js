const form = document.querySelector('#form');
const statusEl = document.querySelector('#status');
const results = document.querySelector('#results');

let py = null;
let latest = null;
let unit = 'cm';

// Only lengths are converted; decrease_rows is a count.
const lengths = [
  'swatch_width', 'swatch_height', 'shoulders',
  'body_ease', 'cardigan_length', 'arm', 'sleeve_ease',
  'sleeve_length', 'sleeve_adjust', 'neck', 'neck_ease'
];

const format = value => Number(value.toFixed(2)).toString();
const roundedFrom = (raw, count, rule) =>
  `Rounded from ${format(raw)} to ${count} (${rule})`;
const display = cm => {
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

    const response = await fetch('./calculator.py');
    if (!response.ok) throw Error('calculator.py could not be loaded');
    py.runPython(await response.text());

    statusEl.textContent = 'Calculator ready';
    document.querySelector('#calculate').disabled = false;
  } catch (error) {
    statusEl.textContent = 'Could not load calculator. Check internet access and reload.';
    console.error(error);
  }
}

document.querySelector('#calculate').disabled = true;
init();

// --------------------------------------------------
// UNIT SWITCHING
// --------------------------------------------------
for (const nextUnit of ['cm', 'inch']) {
  document.querySelector(`#${nextUnit}`).addEventListener('click', () => {
    if (unit === nextUnit) return;

    const factor = nextUnit === 'inch' ? 1 / 2.54 : 2.54;
    for (const key of lengths) {
      const element = form.elements[key];
      if (element && element.value !== '') {
        element.value = format(Number(element.value) * factor);
      }
    }

    unit = nextUnit;
    document.querySelectorAll('.unit').forEach(element => {
      element.textContent = unit === 'inch' ? 'in' : 'cm';
    });

    for (const value of ['cm', 'inch']) {
      const button = document.querySelector(`#${value}`);
      button.classList.toggle('active', value === unit);
      button.setAttribute('aria-pressed', String(value === unit));
    }

    if (latest) render(latest);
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
    for (const element of form.querySelectorAll('input')) {
      if (element.value === '') {
        throw Error(`Enter ${element.name.replaceAll('_', ' ')}`);
      }

      const number = Number(element.value);
      if (!Number.isFinite(number) || number < 0) {
        throw Error(`Invalid ${element.name}`);
      }

      input[element.name] = lengths.includes(element.name) && unit === 'inch'
        ? number * 2.54
        : number;
    }

    if (!Number.isInteger(input.decrease_rows)) {
      throw Error('Neckline shaping rows must be a whole number');
    }

    py.globals.set('input_json', JSON.stringify(input));
    const json = py.runPython(`
import json
result_json = json.dumps(calculate(json.loads(input_json)))
result_json
    `);

    latest = JSON.parse(json);
    render(latest);
    results.hidden = false;
    statusEl.textContent = 'Calculation complete';
    results.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (error) {
    statusEl.textContent = 'Please check inputs: ' + error.message;
    results.hidden = true;
  }
});

// --------------------------------------------------
// DISPLAY RESULTS
// --------------------------------------------------
function render(r) {
  const cards = [
    ['Main Body: Back panel', r.back],
    ['Main Body: Front panel(s)', r.front_each],
    ['Sleeve panel(s)', r.sleeve_each]
  ];

  document.querySelector('#counts').innerHTML = cards.map(([title, count]) => `
    <div class="count">
      <b>${title}</b>
      <strong>${count.pattern_stitches} foundation double crochets</strong> 
      (or ${count.foundation_chains} chains, double crochey across from the 3rd chain)
      <span class="count-detail">${count.pattern_stitches} stitches · ${count.rows} rows</span>
      <span class="count-detail">${count.clusters} x ${count.rows / 5} clusters</span>
      <span class="rounding-note">Stitches ${roundedFrom(count.raw_stitches, count.pattern_stitches, count.stitch_rounding).toLowerCase()}</span>
      <span class="rounding-note">Rows ${roundedFrom(count.raw_rows, count.rows, count.row_rounding).toLowerCase()}</span>
    </div>
  `).join('');

  const n = r.neckline;
  document.querySelector('#neck-summary').textContent =
    `Start with ${n.start_stitches} stitches (${n.start_stitches/6} clusters) and finish with ${n.end_stitches} ` +
    `stitches (${n.end_clusters} clusters). Decrease by ${n.total_decreases} ` +
    `stitches over the final ${n.decrease_rows} rows, starting at panel row ${n.start_row}. ` +
    `${roundedFrom(n.raw_end_stitches, n.end_stitches, n.end_rounding)} ending stitches.`;

  let remainingStitches = n.start_stitches;
    document.querySelector('#schedule').innerHTML = n.per_row.map((value, index) => {remainingStitches -= value;
      return `
    <span><strong>Row ${n.start_row + index}:</strong> ${value} decrease(s) ->  fpdc2tog/bpdc2tog last or first ${value*2} stitches.
    <strong>${remainingStitches} stitches.</strong>
    </span>
  `}).join('');

  // Notes are plain text, not HTML, so contact details cannot inject markup.
  const notes = document.querySelector('#notes');
  notes.replaceChildren();
  for (const note of r.notes) {
    const item = document.createElement('li');
    item.textContent = note;
    notes.append(item);
  }
}

// --------------------------------------------------
// DOWNLOAD SUMMARY
// --------------------------------------------------
document.querySelector('#download').addEventListener('click', () => {
  if (!latest) return;

  const r = latest;
  const n = r.neckline;
  const lines = [
    'AUTUNNO CARDIGAN · CUSTOM STITCH SUMMARY',
    '',
    `Units displayed: ${unit}`,
    `Gauge: 18 stitches x 10 rows across ${display(18 / r.gauge.stitches_per_cm)} x ${display(10 / r.gauge.rows_per_cm)}`,
    '',
    ...['A', 'B', 'C', 'D', 'E'].map(key =>
      `Measure ${key}: ${display(r.measurements[key])}`
    ),
    '',
    ...[
      ['Main Body: Back panel', r.back],
      ['Main Body: Front panel(s)', r.front_each],
      ['Sleeve panel(s)', r.sleeve_each]
    ].map(([label, count]) =>
      `${label}: ${count.pattern_stitches} foundation double crochets (or ${count.foundation_chains} chains, double crochey across from the 3rd chain); ` +
      `${count.clusters} clusters; ${count.rows} rows; ` +
      `${roundedFrom(count.raw_stitches, count.pattern_stitches, count.stitch_rounding)}; ` +
      `${roundedFrom(count.raw_rows, count.rows, count.row_rounding)}`
    ),
    '',
    `Neckline: ${n.start_stitches} to ${n.end_stitches} stitches; ` +
    `${n.end_clusters} ending clusters; ${n.total_decreases} total decreases; ` +
    `shape over ${n.decrease_rows} rows, starting row ${n.start_row}.`,
    `Neckline ending stitches: ${roundedFrom(n.raw_end_stitches, n.end_stitches, n.end_rounding)}.`,
    ...n.per_row.map((value, index) => {
      const totalDecreases = n.per_row.slice(0, index + 1).reduce((sum, decrease) => sum + decrease, 0);
      const remaining = n.start_stitches - totalDecreases;

      return `Body row ${n.start_row + index}: decrease ${value} stitch(es). ${remaining} stitches.`;
}),
    '',
    'NOTES',
    ...r.notes,
    `Reference circumference: ${r.measurements.reference}`
  ];

  const blob = new Blob([lines.join('\n') + '\n'], {
    type: 'text/plain;charset=utf-8'
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'autunno-cardigan-stitchcount-summary.txt';
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

// --------------------------------------------------
// OPTIONAL PHOTO FALLBACK
// --------------------------------------------------
const cardiganPhoto = document.querySelector('#logo');
if (cardiganPhoto) {
  cardiganPhoto.addEventListener('error', event => {
    event.currentTarget.style.display = 'none';
  });
}