"""Autunno basketweave cardigan calculator. All internal lengths are centimetres."""
import math

SWATCH_STITCHES = 18
SWATCH_ROWS = 10
CLUSTER_STITCHES = 6
ROW_REPEAT = 5


def nearest_multiple(value, multiple):
    """Round to the nearest multiple, with at least one full repeat."""
    return max(multiple, math.floor(value / multiple + 0.5) * multiple)


def down_multiple(value, multiple):
    """Round down to a multiple, with at least one full repeat."""
    return max(multiple, math.floor(value / multiple) * multiple)


def calculate(data):
    """Calculate panel counts using the visitor's blocked 18-stitch x 10-row swatch."""
    required = (
        'swatch_width', 'swatch_height', 'shoulders', 'chest', 'body_ease',
        'cardigan_length', 'arm', 'sleeve_ease', 'sleeve_length',
        'sleeve_adjust', 'neck', 'neck_ease', 'decrease_rows',
    )
    try:
        d = {key: float(data[key]) for key in required}
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError('All measurement fields must contain numbers') from exc

    for key, value in d.items():
        if not math.isfinite(value) or value < 0:
            raise ValueError(f'{key} must be a finite non-negative number')

    for key in ('swatch_width', 'swatch_height', 'shoulders', 'cardigan_length',
                'arm', 'sleeve_length', 'neck'):
        if d[key] <= 0:
            raise ValueError(f'{key} must be greater than zero')

    if not d['decrease_rows'].is_integer() or d['decrease_rows'] < 1:
        raise ValueError('Neckline shaping rows must be a positive whole number')

    # Measurements A-E
    use_chest = d['chest'] > d['shoulders']
    reference = d['chest'] if use_chest else d['shoulders']
    reference_name = 'chest' if use_chest else 'shoulders'
    a = (reference + d['body_ease']) / 2
    b = d['cardigan_length'] - 9
    c = (d['arm'] + d['sleeve_ease']) / 2
    sleeve_working = d['sleeve_length'] - d['sleeve_adjust']
    e = (d['neck'] + d['neck_ease']) / 2

    if min(a, b, c, sleeve_working, e) <= 0:
        raise ValueError('Adjusted measurements must be greater than zero')

    # No finished-panel calibration or stretch correction is applied.
    stitch_per_cm = SWATCH_STITCHES / d['swatch_width']
    row_per_cm = SWATCH_ROWS / d['swatch_height']

    back = nearest_multiple(a * stitch_per_cm, CLUSTER_STITCHES)
    front = down_multiple(back / 2, CLUSTER_STITCHES)
    sleeve = nearest_multiple(2 * c * stitch_per_cm, CLUSTER_STITCHES)
    body_rows = nearest_multiple(b * row_per_cm, ROW_REPEAT)
    sleeve_rows = nearest_multiple(sleeve_working * row_per_cm, ROW_REPEAT)

    target_cm = (a - e) / 2
    if target_cm <= 0:
        raise ValueError('Neck opening is too wide for the calculated panel width')
    end = min(front, down_multiple(target_cm * stitch_per_cm, CLUSTER_STITCHES))

    decrease_rows = int(d['decrease_rows'])
    if decrease_rows > body_rows:
        raise ValueError('Neckline shaping rows cannot exceed body panel rows')

    total_decreases = front - end
    schedule = []
    previous = 0
    for i in range(1, decrease_rows + 1):
        cumulative = math.floor(total_decreases * i / decrease_rows + 0.5)
        schedule.append(cumulative - previous)
        previous = cumulative

    return {
        'measurements': {
            'A': a, 'B': b, 'C': c, 'D': sleeve_working, 'E': e,
            'reference': reference_name,
            'neckline_shoulder_width': target_cm,
        },
        'gauge': {
            'stitches_per_cm': stitch_per_cm,
            'rows_per_cm': row_per_cm,
            'swatch_stitches': SWATCH_STITCHES,
            'swatch_rows': SWATCH_ROWS,
        },
        'back': {
            'pattern_stitches': back, 'foundation_chains': f'{back} + 2',
            'clusters': back // 6, 'rows': body_rows,
        },
        'front_each': {
            'pattern_stitches': front, 'foundation_chains': f'{front} + 2',
            'clusters': front // 6, 'rows': body_rows,
        },
        'sleeve_each': {
            'pattern_stitches': sleeve, 'foundation_chains': f'{sleeve} + 2',
            'clusters': sleeve // 6, 'rows': sleeve_rows,
        },
        'neckline': {
            'start_stitches': front, 'end_stitches': end,
            'end_clusters': end // 6, 'total_decreases': total_decreases,
            'decrease_rows': decrease_rows,
            'start_row': body_rows - decrease_rows + 1,
            'per_row': schedule,
        },
        'notes': [
            'Rows are calculated directly from your blocked 18-stitch × 10-row gauge.',
            'Panel rows are rounded to the nearest 5-row repeat.',
            'For any questions or if you get stuck, contact me on Instagram/TikTok @rozalealabel_crochet or by email at info@rozalealabel.com.',
        ],
    }