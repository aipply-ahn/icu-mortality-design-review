# common.py is not published: it holds the HTTP helpers and the contact address sent to the APIs (OpenAlex "mailto").
# To rerun download_v6.py, provide:
import os, json, urllib.request
MAILTO = os.environ.get('OPENALEX_MAILTO', '')
UA = 'icu-mortality-design-review (research script)'
def openalex_get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA})))
