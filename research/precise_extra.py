from research.precise_fetch import get,ThreadPoolExecutor,date
import csv


def selected():
    with open('results/precise-search-v1.csv') as f:
        return sorted({date.fromisoformat(r['date']) for r in csv.DictReader(f) if float(r['km'])<=30})


if __name__=='__main__':
    jobs=[(d,s,k) for d in selected() for s in 'ABC' for k in ('COM','KIN')]
    with ThreadPoolExecutor(4) as pool:
        print(sum(pool.map(get,jobs)),len(jobs))
