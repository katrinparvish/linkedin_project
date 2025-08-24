from flask import Flask, render_template, request, send_file
from scraper.linkedin_scraper import LinkedInScraper
from data_exporter.csv_writer import save_to_csv

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        job_title = request.form['job_title']
        location = request.form.get('location', '')
        num_results = int(request.form.get('num_results', 10))

        scraper = LinkedInScraper()
        jobs = scraper.scrape_jobs(job_title, location, num_results)

        if jobs:
            filename = f'jobs_{job_title.replace(" ", "_")}.csv'
            if save_to_csv(jobs, filename):
                return send_file(filename, as_attachment=True, download_name=filename)
            else:
                return "error saving file"
        else:
            return "no job found or an error occurred"

    return render_template('index.html')

if __name__ == '__main__':
     app.run(debug=True)
