"""Zomato Bangalore restaurant analytics: cleaning + dashboard data export.

Source: Kaggle "Zomato Bangalore Restaurants" by Himanshu Poddar
https://www.kaggle.com/datasets/himanshupoddar/zomato-bangalore-restaurants
Download (no login): https://www.kaggle.com/api/v1/datasets/download/himanshupoddar/zomato-bangalore-restaurants

Usage: python3 analysis.py [path-to-zomato.zip-or-csv]
Writes data.json (compact row arrays) next to this script and prints findings.
"""
import json, re, sys, zipfile
from pathlib import Path
import pandas as pd

COLS = ['name','online_order','book_table','rate','votes','location','rest_type',
        'cuisines','approx_cost(for two people)','listed_in(type)','listed_in(city)']

def load(path):
    if str(path).endswith('.zip'):
        with zipfile.ZipFile(path) as z:
            with z.open('zomato.csv') as f:
                return pd.read_csv(f, usecols=COLS, low_memory=False)
    return pd.read_csv(path, usecols=COLS, low_memory=False)

def clean(df):
    raw_rows = len(df)
    df = df.copy()
    # Parse rating "4.1/5" -> 4.1 ; "NEW"/"-" -> NaN
    df['rating'] = df['rate'].astype(str).str.extract(r'(\d+(?:\.\d+)?)\s*/')[0].astype(float)
    df.loc[(df['rating'] < 1) | (df['rating'] > 5), 'rating'] = pd.NA
    # Cost "1,200" -> 1200 ; implausible values -> NaN
    df['cost'] = (df['approx_cost(for two people)'].astype(str)
                  .str.replace(',', '', regex=False).str.extract(r'(\d+)')[0].astype(float))
    df.loc[(df['cost'] < 50) | (df['cost'] > 20000), 'cost'] = pd.NA
    df['votes'] = pd.to_numeric(df['votes'], errors='coerce').fillna(0).astype(int)
    for c in ['name','location','cuisines','rest_type','listed_in(type)']:
        df[c] = df[c].astype(str).str.strip().replace({'nan': None, '': None})
    df['online'] = (df['online_order'] == 'Yes').astype(int)
    df['book'] = (df['book_table'] == 'Yes').astype(int)
    df['cuisine_list'] = df['cuisines'].fillna('').apply(
        lambda s: [x.strip() for x in s.split(',') if x.strip()])
    df['rest_primary'] = df['rest_type'].fillna('Other').str.split(',').str[0].str.strip()
    df = df.dropna(subset=['name', 'location'])
    # Same restaurant is listed under multiple categories; keep one row per
    # name+location, preferring the listing with most votes.
    df = (df.sort_values(['votes', 'rating'], ascending=False)
            .drop_duplicates(['name', 'location'], keep='first')
            .sort_values('votes', ascending=False).reset_index(drop=True))
    print(f'raw rows {raw_rows:,} -> unique restaurants {len(df):,}')
    print(f"rated {df['rating'].notna().mean():.1%}, with cost {df['cost'].notna().mean():.1%}")
    return df

def findings(df):
    rated = df.dropna(subset=['rating'])
    print('\nKEY FINDINGS')
    print(f"Restaurants: {len(df):,} | areas: {df['location'].nunique()} | total votes: {df['votes'].sum():,}")
    print(f"Avg rating {rated['rating'].mean():.2f} | median cost for two Rs {df['cost'].median():.0f}")
    print(f"Online ordering: {df['online'].mean():.1%} | table booking: {df['book'].mean():.1%}")
    print('Top areas:\n', df['location'].value_counts().head(5).to_string())
    cuis = df.explode('cuisine_list')['cuisine_list'].value_counts()
    print('Top cuisines:\n', cuis.head(8).to_string())
    for col in ['online', 'book']:
        g = rated.groupby(col)['rating'].agg(['mean', 'count'])
        print(col, g.round(3).to_dict())
    bands = pd.cut(df['cost'], [0, 300, 600, 1000, 1500, 1e9],
                   labels=['<=300', '301-600', '601-1000', '1001-1500', '1500+'])
    print(df.groupby(bands, observed=True).agg(
        n=('name', 'size'), rating=('rating', 'mean'), votes=('votes', 'median')).round(2).to_string())
    print('Cost-rating correlation:', round(df[['cost', 'rating']].corr().iloc[0, 1], 3))
    top = df[df['votes'] >= 500].nlargest(10, 'rating')[['name','location','rating','votes','cost']]
    print('Top rated (500+ votes):\n', top.to_string(index=False))

def export(df, out):
    rows = [[r.name, r.location, None if pd.isna(r.rating) else float(r.rating), int(r.votes),
             None if pd.isna(r.cost) else int(r.cost), int(r.online), int(r.book),
             '|'.join(r.cuisine_list), r.rest_primary, getattr(r, '_10')]
            for r in df.itertuples()]
    payload = {'fields': ['name','area','rating','votes','cost','online','book','cuisines','type','listed'],
               'rows': rows}
    Path(out).write_text(json.dumps(payload, separators=(',', ':'), ensure_ascii=False))
    print(f'wrote {out} ({Path(out).stat().st_size/1024:.0f} KB, {len(rows):,} rows)')

if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else 'zomato.zip'
    df = clean(load(src))
    findings(df)
    export(df, Path(__file__).with_name('data.json'))
