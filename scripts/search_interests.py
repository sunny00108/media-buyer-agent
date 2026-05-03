from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.targetingsearch import TargetingSearch
from dotenv import load_dotenv
import os, json

load_dotenv()
FacebookAdsApi.init(os.environ['META_APP_ID'], os.environ['META_APP_SECRET'], os.environ['META_ACCESS_TOKEN'])

terms = ['commercial real estate', 'retail store', 'small business', 'shop rental', 'renting']
results_all = {}
for term in terms:
    results = TargetingSearch.search(params={'q': term, 'type': 'adinterest', 'limit': 3})
    results_all[term] = [{'id': r['id'], 'name': r['name']} for r in results]

print(json.dumps(results_all, indent=2))
