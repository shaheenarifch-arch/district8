import unittest, json, re
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'dist'
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.images=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='a':self.links.append(d)
        if tag=='img':self.images.append(d)
class TestSite(unittest.TestCase):
    def test_stage_one_only(self):
        cfg=json.loads((ROOT/'config/site.json').read_text());self.assertEqual(cfg['stage'],1)
        self.assertEqual(len(list(D.glob('*.html'))),7)
        alltext=' '.join(p.read_text() for p in D.glob('*.html'))
        for term in ['Paid for by','Donate','Volunteer','Election Day','nomination papers','military academy']:
            self.assertNotIn(term,alltext)
    def test_local_links_and_external_security(self):
        for p in D.glob('*.html'):
            parser=Links();parser.feed(p.read_text())
            for a in parser.links:
                href=a.get('href','')
                if href.startswith('http'):
                    self.assertEqual(a.get('target'),'_blank');self.assertIn('noopener',a.get('rel',''))
                elif href and not href.startswith('#'):
                    self.assertTrue((D/href).exists(),(p.name,href))
            for img in parser.images:self.assertIn('alt',img)
    def test_metadata_and_forms(self):
        for p in D.glob('*.html'):
            s=p.read_text();self.assertIn('name="description"',s);self.assertIn('og:title',s);self.assertIn('lang="en"',s);self.assertIn('href="#main"',s)
        # A form with an endpoint is enabled; a form without one is shown disabled (never a false success).
        import json,re
        cfg=json.loads((ROOT/'config'/'site.json').read_text()) if (ROOT/'config'/'site.json').exists() else {}
        c=(D/'contact.html').read_text();btn=re.search(r'<button type="submit"[^>]*>',c).group(0)
        if cfg.get('contact_form_endpoint'):
            self.assertTrue(cfg['contact_form_endpoint'].startswith('https://'));self.assertNotIn('disabled',btn);self.assertIn(f'data-endpoint="{cfg["contact_form_endpoint"]}"',c)
        else:self.assertIn('disabled',btn)
    def test_feeds(self):
        import xml.etree.ElementTree as ET
        ET.parse(D/'sitemap.xml');ET.parse(D/'feed.xml')
if __name__=='__main__':unittest.main()
