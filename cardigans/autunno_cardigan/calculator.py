import math


def nearest_multiple(value, multiple):
    """Round to the nearest multiple, with a minimum of one multiple."""
    return max(
        multiple,
        int(math.floor(value / multiple + 0.5)) * multiple
    )


def down_multiple(value, multiple):
    """Round down to a multiple, with a minimum of one multiple."""
    return max(
        multiple,
        math.floor(value / multiple) * multiple
    )


def calculate(data):
    """Calculate cardigan stitch counts, row counts and neckline shaping."""

    # Convert all submitted values to numbers.
    d = {key: float(value) for key, value in data.items()}

    # Check that all values are finite and non-negative.
    for key, value in d.items():
        if not math.isfinite(value) or value < 0:
            raise ValueError(
                f'{key} must be a finite non-negative number'
            )

    # Measurements that must be greater than zero.
    required_positive = (
        'swatch_width',
        'swatch_height',
        'panel_rows',
        'panel_height',
        'shoulders',
        'cardigan_length',
        'arm',
        'sleeve_length',
        'neck',
    )

    for key in required_positive:
        if d[key] <= 0:
            raise ValueError(f'{key} must be greater than zero')

    # --------------------------------------------------
    # BODY AND SLEEVE MEASUREMENTS
    # --------------------------------------------------

    # Use chest measurement if it is larger than shoulders.
    if d['chest'] > 0 and d['chest'] > d['shoulders']:
        reference = d['chest']
        reference_name = 'chest'
    else:
        reference = d['shoulders']
        reference_name = 'shoulders'

    # A: Body half-width.
    a = (reference + d['body_ease']) / 2

    # B: Body length, excluding the fixed 9 cm allowance.
    b = d['cardigan_length'] - 9

    # C: Sleeve half-width.
    c = (d['arm'] + d['sleeve_ease']) / 2

    # D: Sleeve length after adjustment.
    sleeve_adjust = d['sleeve_adjust']
    sleeve_working = d['sleeve_length'] - sleeve_adjust

    # E: Neck half-width.
    e = (d['neck'] + d['neck_ease']) / 2

    if min(a, b, c, sleeve_working, e) <= 0:
        raise ValueError(
            'Adjusted measurements must be greater than zero'
        )

    # --------------------------------------------------
    # GAUGE CALCULATIONS
    # --------------------------------------------------

    # Blocked swatch: 18 stitches x 15 rows.
    stitch_per_cm = 18 / d['swatch_width']
    swatch_row_per_cm = 15 / d['swatch_height']

    # Calibrate row gauge using the measured finished panel.
    row_per_cm = d['panel_rows'] / d['panel_height']

    # Compare the finished panel row gauge with the swatch.
    row_correction_factor = (
        row_per_cm / swatch_row_per_cm
    )

    # --------------------------------------------------
    # STITCH CALCULATIONS
    # --------------------------------------------------

    # Back panel.
    back = nearest_multiple(
        a * stitch_per_cm,
        6
    )

    # Each front panel.
    front = down_multiple(
        back / 2,
        6
    )

    # Each sleeve panel.
    sleeve = nearest_multiple(
        2 * c * stitch_per_cm,
        6
    )

    # --------------------------------------------------
    # ROW CALCULATIONS
    # --------------------------------------------------

    # Body rows use the calibrated finished-panel row gauge.
    body_rows = nearest_multiple(
        b * row_per_cm,
        5
    )

    # Sleeve rows use the same calibrated row gauge.
    sleeve_rows = nearest_multiple(
        sleeve_working * row_per_cm,
        5
    )

    # --------------------------------------------------
    # NECKLINE CALCULATIONS
    # --------------------------------------------------

    # Each cluster is six stitches.
    # Neckline-side shoulder width is (A - E) / 2.
    target_cm = (a - e) / 2

    if target_cm <= 0:
        raise ValueError(
            'Neck opening is too wide for the calculated panel width'
        )

    end = down_multiple(
        target_cm * stitch_per_cm,
        6
    )

    # The neckline cannot finish wider than the starting front.
    if end > front:
        end = front

    decrease_rows = int(d['decrease_rows'])

    if decrease_rows < 1 or decrease_rows > body_rows:
        raise ValueError(
            'Neckline decrease rows must be between 1 '
            'and the body row count'
        )

    total_decreases = front - end

    # Distribute decreases as evenly as possible across shaping rows.
    schedule = []
    previous = 0

    for i in range(1, decrease_rows + 1):
        cumulative = math.floor(
            total_decreases * i / decrease_rows + 0.5
        )

        schedule.append(cumulative - previous)
        previous = cumulative

    # --------------------------------------------------
    # RETURN RESULTS
    # --------------------------------------------------

    return {
        'measurements': {
            'A': a,
            'B': b,
            'C': c,
            'D': sleeve_working,
            'E': e,
            'reference': reference_name,
            'neckline_shoulder_width': target_cm,
        },

        'gauge': {
            'stitches_per_cm': stitch_per_cm,
            'swatch_rows_per_cm': swatch_row_per_cm,
            'calibrated_rows_per_cm': row_per_cm,
            'row_correction_factor': row_correction_factor,
        },

        'back': {
            'pattern_stitches': back,
            'foundation_chains': f'{back} + 2' ,
            'clusters': back // 6,
            'rows': body_rows,
        },

        'front_each': {
            'pattern_stitches': front,
            'foundation_chains': f'{front} + 2',
            'clusters': front // 6,
            'rows': body_rows,
        },

        'sleeve_each': {
            'pattern_stitches': sleeve,
            'foundation_chains': f'{sleeve} + 2',
            'clusters': sleeve // 6,
            'rows': sleeve_rows,
        },

        'neckline': {
            'start_stitches': front,
            'end_stitches': end,
            'end_clusters': end // 6,
            'total_decreases': total_decreases,
            'decrease_rows': decrease_rows,
            'start_row': body_rows - decrease_rows + 1,
            'per_row': schedule,
        },

        'notes': [
            'For any questions or if you get stuck, please contact me on Instagram/Tiktok @rozalealabel_crochet or by email at info@rozalealabel.com',
        ],
    }
