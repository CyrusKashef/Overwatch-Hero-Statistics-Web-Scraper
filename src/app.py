from flask import Flask, render_template, request, send_file
from io import BytesIO
from hero_stat_scrape import (
    get_csv_for_hero, HERO_LIST, InputEnum, RegionEnum, TierEnum
)

app = Flask(__name__)

# Generate choices for dropdowns
HERO_CHOICES = sorted([str(h) for h in HERO_LIST])
INPUT_CHOICES = [str(i) for i in InputEnum]
REGION_CHOICES = [str(r) for r in RegionEnum]
TIER_CHOICES = [str(t) for t in TierEnum]


@app.route('/')
def index():
    """Display the download form"""
    return render_template('index.html',
                         heroes=HERO_CHOICES,
                         inputs=INPUT_CHOICES,
                         regions=REGION_CHOICES,
                         tiers=TIER_CHOICES)


@app.route('/download', methods=['POST'])
def download_csv():
    """Generate and download the CSV file"""
    try:
        target_hero = request.form.get('hero')
        target_input = request.form.get('input')
        target_region = request.form.get('region')
        
        # Validate inputs
        if not all([target_hero, target_input, target_region]):
            return "Missing required fields", 400
        
        # Get the CSV content
        filename, csv_content = get_csv_for_hero(
            target_hero=target_hero,
            target_input=target_input,
            target_region=target_region
        )
        
        # Convert to bytes and return as download
        csv_bytes = BytesIO(csv_content.encode('utf-8'))
        csv_bytes.seek(0)
        
        return send_file(
            csv_bytes,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return f"Error generating CSV: {str(e)}", 500


if __name__ == '__main__':
    app.run(debug=True)
