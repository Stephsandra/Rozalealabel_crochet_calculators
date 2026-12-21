"""Pure Python basketweave cardigan calculator; all measurements in centimetres."""
import math


def nearest_multiple(value, multiple):
    return max(multiple, int(math.floor(value / multiple + 0.5)) * multiple)


def down_multiple(value, multiple):
    return max(multiple, math.floor(value / multiple) * multiple)


def calculate(data):
    d = {k: float(v) for k, v in data.items()}
    for k, v in d.items():
        if not math.isfinite(v) or v < 0:
            raise ValueError(f'{k} must be a finite non-negative number')
    for k in ('swatch_width', 'swatch_height', 'shoulders', 'cardigan_length', 'arm', 'sleeve_length', 'neck'):
        if d[k] <= 0:
            raise ValueError(f'{k} must be greater than zero')
    if d['chest'] > 0 and d['chest'] > d['shoulders']:
        reference = d['chest']
        reference_name = 'chest'
    else:
        reference = d['shoulders']
        reference_name = 'shoulders'
    a = (reference + d['body_ease']) / 2
    b = d['cardigan_length'] - 9
    c = (d['arm'] + d['sleeve_ease']) / 2
    sleeve_adjust = d['sleeve_adjust']
    sleeve_working = d['sleeve_length'] - sleeve_adjust
    e = (d['neck'] + d['neck_ease']) / 2
    if min(a, b, c, sleeve_working, e) <= 0:
        raise ValueError('Adjusted measurements must be greater than zero')
    # ----------------------------------------
	# GAUGE CALCULATIONS
	# ----------------------------------------
	
	# User's blocked gauge swatch
	stitch_per_cm = 18 / d['swatch_width']
	row_per_cm = 15 / d['swatch_height']
	
	
	# ----------------------------------------
	# GARMENT STRETCH CORRECTION
	# ----------------------------------------
	
	# Your original blocked swatch:
	# 15 rows measured 9 cm
	
	DESIGNER_ROWS_PER_CM = 15 / 9
	
	# Your finished cardigan panel:
	# 50 rows measured 39 cm
	
	FINISHED_ROWS_PER_CM = 50 / 39
	
	# Calculate the correction factor
	ROW_CORRECTION_FACTOR = (
		FINISHED_ROWS_PER_CM / DESIGNER_ROWS_PER_CM
	)
	
	# Correction factor ≈ 0.7692
	
	
	# ----------------------------------------
	# STITCH CALCULATIONS
	# ----------------------------------------
	
	# Back panel
	back = nearest_multiple(
		a * stitch_per_cm,
		6
	)
	
	# Each front panel
	front = down_multiple(
		back / 2,
		6
	)
	
	# Each sleeve panel
	sleeve = nearest_multiple(
		2 * c * stitch_per_cm,
		6
	)
	
	
	# ----------------------------------------
	# ROW CALCULATIONS
	# ----------------------------------------
	
	# Back and front panels:
	# Apply garment stretch correction
	
	body_rows = nearest_multiple(
		b * row_per_cm * ROW_CORRECTION_FACTOR,
		5
	)
	
	# Sleeve panels:
	# Use the user's original blocked gauge
	
	sleeve_rows = nearest_multiple(
		sleeve_working * row_per_cm,
		5
	)
    # Each cluster is six stitches; the front's neckline-side shoulder width is (A-E)/2.
    target_cm = (a - e) / 2
    if target_cm <= 0:
        raise ValueError('Neck opening is too wide for the calculated panel width')
    end = down_multiple(target_cm * stitch_per_cm, 6)
    if end > front:
        end = front
    decrease_rows = int(d['decrease_rows'])
    if decrease_rows < 1 or decrease_rows > body_rows:
        raise ValueError('Neckline decrease rows must be between 1 and the body row count')
    total_decreases = front - end
    # Evenly distribute decreases across the shaping rows.
    schedule = []
    previous = 0
    for i in range(1, decrease_rows + 1):
        cumulative = math.floor(total_decreases * i / decrease_rows + 0.5)
        schedule.append(cumulative - previous)
        previous = cumulative
    # distribute any final zero rows at the end only if <=5; otherwise distribute through schedule
    # Balanced rounding above naturally distributes zeros when the rate is <1.
    return {
        'measurements': {'A': a, 'B': b, 'C': c, 'D': sleeve_working, 'E': e,
                         'reference': reference_name, 'neckline_shoulder_width': target_cm},
        'gauge': {'stitches_per_cm': stitch_per_cm, 'rows_per_cm': row_per_cm, 'unadjusted_body_rows': raw_body_rows, 'body_stretch_pct': stretch_pct},
        'back': {'pattern_stitches': back, 'foundation_chains': back + 2, 'clusters': back // 6, 'rows': body_rows},
        'front_each': {'pattern_stitches': front, 'foundation_chains': front + 2, 'clusters': front // 6, 'rows': body_rows},
        'sleeve_each': {'pattern_stitches': sleeve, 'foundation_chains': sleeve + 2, 'clusters': sleeve // 6, 'rows': sleeve_rows},
        'neckline': {'start_stitches': front, 'end_stitches': end, 'end_clusters': end // 6,
                     'total_decreases': total_decreases, 'decrease_rows': decrease_rows,
                     'start_row': body_rows - decrease_rows + 1, 'per_row': schedule},
        'notes': ['Foundation chains include +2 turning/setup chains, not pattern stitches.',
                  'Sleeves are worked flat across the full arm circumference (2 x measure C).',
                  'Body rows use the selected estimated stretch adjustment; sleeve rows do not. Both are rounded to 5-row blocks.',
                  'Neckline decreases are stitch-level planning counts; adapt shaping to your actual basketweave instructions.']
    }
