import csv

def save_to_csv(jobs, filename):
    if not jobs:
        return False

    try:
        with open(filename, 'w', newline='', encoding='utf-8-sig') as file:
            writer = csv.DictWriter(file, fieldnames=['title', 'company', 'location', 'link'])
            writer.writeheader()
            writer.writerows(jobs)
        return True
    except Exception as e:
        print(f"error in saving csv: {e}")
        return False
    
