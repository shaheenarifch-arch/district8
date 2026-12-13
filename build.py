#!/usr/bin/env python3
"""Generate stage-gated static pages. Python standard library only."""
import json, html, shutil, re
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/'config/site.json').read_text())
STAGE=int(C['stage']); assert 1<=STAGE<=5
assert C['party_route'] in ('TBD','democrat','republican','unenrolled')
if STAGE>=2:
    assert C['committee_name'].strip() and C['donation_url'].startswith('https://'), 'Stage 2+ requires committee_name and HTTPS donation_url'
if STAGE>=3: assert C['party_route']!='TBD', 'Set party_route before Stage 3'
D=ROOT/'dist'
if D.exists(): shutil.rmtree(D)
D.mkdir()
shutil.copytree(ROOT/'assets',D/'assets')
E=lambda s:html.escape(str(s),quote=True)
OFFICIAL={'rmv':'https://www.mass.gov/orgs/massachusetts-registry-of-motor-vehicles','211':'https://mass211.org/','legislature':'https://malegislature.gov/','findleg':'https://malegislature.gov/Search/FindMyLegislator','state':'https://www.sec.state.ma.us/','hopkinton':'https://www.hopkintonma.gov/','holliston':'https://www.townofholliston.us/','sherborn':'https://www.sherbornma.org/','millis':'https://www.millisma.gov/'}
def a(url,label,external=True):
    return f'<a href="{E(url)}"'+(' target="_blank" rel="noopener noreferrer"' if external else '')+f'>{E(label)}</a>'
def local(slug,label):return a(slug+'.html',label,False)
def fields(items):
    s=''
    for name,label,typ,helptext in items:
        fid='field-'+name
        if typ=='town': ctrl=f'<select id="{fid}" name="{name}" required><option value="">Choose your town</option>'+''.join(f'<option>{E(x)}</option>' for x in ['Hopkinton','Holliston','Sherborn','Millis','Other'])+'</select>'
        elif typ=='interests':ctrl=f'<select id="{fid}" name="{name}" required><option value="">Choose an interest</option>'+''.join(f'<option>{E(x)}</option>' for x in ['Door-knocking','Phone calls','Events','Lawn sign','Host a coffee'])+'</select>'
        elif typ=='message':ctrl=f'<textarea id="{fid}" name="{name}" required aria-describedby="help-{name}"></textarea>'
        else:ctrl=f'<input id="{fid}" name="{name}" type="{typ}" required aria-describedby="help-{name}">'
        s+=f'<label for="{fid}">{E(label)}</label>{ctrl}<small id="help-{name}">{E(helptext)}</small>'
    return s
def form(endpoint,items,button='Send',privacy='Used only to reply to you. Never sold or shared.'):
    configured=bool(C.get(endpoint))
    status='This form is not accepting submissions yet. [CONFIRM FORM ENDPOINT]' if not configured else ''
    return f'<div class="form-panel"><form data-endpoint="{E(C.get(endpoint,""))}"><div class="honeypot" aria-hidden="true"><label for="website">Leave blank</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div>{fields(items)}<p class="help">{E(privacy)}</p><button type="submit"'+(' disabled' if not configured else '')+f'>{E(button)}</button><p class="form-status" role="status" aria-live="polite">{E(status)}</p></form></div>'
NAME=('name','Name','text','How should we address you?'); EMAIL=('email','Email','email','Where can we reply?'); TOWN=('town','Town','town','Select your town, or Other.'); MSG=('message','Message','message','Please avoid sharing sensitive personal information.'); PHONE=('phone','Phone','tel','Only if you want to be contacted by phone.'); ADDRESS=('address','Address','text','Private request details. Never displayed publicly.')
P={}
def page(slug,title,description,body,stage=1):P[slug]=(title,description,body,stage)
page('index','Home','Shaheen Arif, Hopkinton neighbor and problem solver.',f'''<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">Hopkinton · MetroWest</p><h1>Shaheen Arif — Hopkinton neighbor, problem solver</h1><p>Learning, listening, and sharing practical resources on local and state issues.</p><a class="button hero-cta" href="about.html">Get to know Shaheen</a></div><img class="hero-photo" src="assets/shaheen-headshot.jpg" width="800" height="800" alt="Shaheen Arif in a navy blazer and light blue shirt, smiling"></div></section><section class="section wrap"><h2>Issues across the district</h2><div class="cards"><article class="card"><h3>Hopkinton: safe heat for seniors</h3><p>Heating problems at an assisted living facility, and the state’s role in oversight.</p>{local('issues','Read about the issue')}</article><article class="card"><h3>Holliston: fair state school aid</h3><p>Chapter 70 aid is a shrinking share of the school budget.</p>{local('issues','Read about the issue')}</article><article class="card"><h3>Sherborn: property tax burden</h3><p>Among the region’s highest tax bills, and relief for fixed incomes.</p>{local('issues','Read about the issue')}</article><article class="card"><h3>Millis: reliable water</h3><p>Water-meter replacement and conservation notices.</p>{local('issues','Read about the issue')}</article></div></section><section class="section wrap"><h2>Stay in touch</h2><p>About one email a month on Hopkinton and MetroWest issues. Unsubscribe anytime.</p>{form('newsletter_form_endpoint',[EMAIL],'Sign up','Local updates only. Unsubscribe anytime.')}</section>''')
page('about','About Shaheen','Shaheen Arif\u2019s story: public service in Punjab, a new home in Hopkinton, and 25 years in technology.','''<h1>Meet Shaheen</h1>
<figure class="portrait"><img src="assets/shaheen-family.jpg" width="975" height="975" alt="Shaheen Arif with his wife and their three children, sitting on a stone wall at a riverside overlook" loading="lazy"><figcaption>Shaheen with his family.</figcaption></figure>
<h2>Where it began</h2>
<p>Shaheen grew up in Bhaddar, near Kharian, in Gujrat district, Punjab, Pakistan, where he still owns ancestral land. He was raised in a family of eleven \u2014 a whole cricket team, and it was fun. He went through school, college and university hoping to become an engineer. When that door didn\u2019t open, he joined the military for a job.</p>
<p>He earned a Bachelor of Science and went on to graduate study in Mass Communication at Allama Iqbal Open University (2003\u20132005). [CONFIRM exact credentials against documents]</p>
<h2>A life of public service</h2>
<p>From 1999 to 2010, Shaheen served ten years in Pakistan\u2019s military, where his work included data centers and networking.</p>
<p>From 2004 to 2005, he spent a year in Sierra Leone with UNAMSIL, the United Nations Mission in Sierra Leone, where he witnessed firsthand the suffering of people living through the aftermath of war. That year stayed with him.</p>
<p>After leaving the military, he worked as a real estate agent in DHA Lahore for five years, from 2011 to 2015.</p>
<p>In December 2015, voters elected Shaheen chairman of his union council in Gujrat district, a local government seat he held until June 2019, when he moved to the United States. He also served on the District Council from 2015 to 2018.</p>
<p>In October 2018, the Local Councils Association of the Punjab elected him its Information Secretary.</p>
<p>[CONFIRM: Shaheen to add what public service taught him \u2014 a problem he solved for neighbors as chairman]</p>
<h2>A new home in Massachusetts</h2>
<p>In June 2019, Shaheen came to the United States with almost nothing. The family borrowed money for the plane tickets, and the five of them landed at Philadelphia International Airport. That is where their American dream began. They lived first in Warrington, Pennsylvania, before settling in Hopkinton, where Shaheen and his wife are raising their three children.</p>
<p>[CONFIRM: Shaheen to add what drew the family to Hopkinton and what they love about it]</p>
<figure class="portrait"><img src="assets/shaheen-hajra-home.jpg" width="827" height="1103" alt="Shaheen Arif and his wife standing together in their living room" loading="lazy"><figcaption>Shaheen and his wife at home. [CONFIRM permission and whether to name her]</figcaption></figure>
<figure class="portrait"><img src="assets/shaheen-family-carousel.jpg" width="1471" height="1103" alt="Shaheen Arif taking a selfie with his family on a carousel" loading="lazy"><figcaption>Family time on the carousel. [CONFIRM where and when]</figcaption></figure>
<h2>25 years in technology</h2>
<p>Shaheen has spent 25 years in IT. Today he works in the Mass General Brigham network as a system designer, handling one of its most critical applications, and leads AI transformation work at MGB, helping hospital teams adopt AI safely while protecting patient privacy.</p>
<p>Earlier in his U.S. career he worked as a ServiceNow developer and administrator at Academy Mortgage Corporation, a Senior Principal Software Engineer at Dell Technologies, and a project manager at TechWise Digital. [CONFIRM titles and order]</p>
<p>He holds the PMP project management certification and ServiceNow certifications. [CONFIRM exact list]</p>
<figure class="portrait portrait-sm"><img src="assets/shaheen-knowledge25.jpg" width="621" height="1103" alt="Shaheen Arif wearing a headset and a ServiceNow Knowledge 25 badge while handling live support for mission-critical applications at the conference" loading="lazy"><figcaption>On the live support team at ServiceNow Knowledge 25, handling mission-critical applications.</figcaption></figure>
<h2>Building things</h2>
<p>Shaheen is the editor of Boston Daily, a Boston and Massachusetts news site, and founded GetServices.ai to help small businesses put AI to practical use.</p>
<h2>Serving Hopkinton</h2>
<p>In November 2026, Shaheen applied to serve on Hopkinton\u2019s Appropriation Committee, Capital Improvement Committee and Elmwood Reuse Committee. Appointments are made by the Select Board. [CONFIRM status; update only upon appointment]</p>
<figure class="portrait"><img src="assets/shaheen-mass-dems.jpg" width="1196" height="897" alt="Shaheen Arif with the Chair of the Massachusetts Democratic Party at a Mass Dems event" loading="lazy"><figcaption>Shaheen with Steve Kerrigan, Chair of the Massachusetts Democratic Party. [CONFIRM written permission to publish before launch]</figcaption></figure>
<h2>At a glance</h2>
<h3>Public service</h3>
<ul class="list"><li>Pakistan military, ten years (1999\u20132010)</li><li>UNAMSIL, United Nations Mission in Sierra Leone (2004\u20132005)</li><li>Real estate agent, DHA Lahore (2011\u20132015)</li><li>Union Council Chairman, Gujrat district, Punjab (December 2015 \u2013 June 2019)</li><li>District Council member (2015\u20132018)</li><li>Information Secretary, Local Councils Association of the Punjab (elected October 2018)</li><li>Hopkinton committee applicant (2026) [CONFIRM]</li></ul>
<h3>Professional</h3>
<ul class="list"><li>Mass General Brigham: system designer, AI transformation</li><li>Dell Technologies, Senior Principal Software Engineer [CONFIRM]</li><li>Academy Mortgage Corporation, ServiceNow Developer/Administrator [CONFIRM]</li><li>TechWise Digital, Project Manager [CONFIRM]</li><li>PMP and ServiceNow certifications [CONFIRM]</li></ul>
<h3>Community</h3>
<ul class="list"><li>Editor, Boston Daily</li><li>Founder, GetServices.ai</li><li>[CONFIRM: local groups, faith or school involvement, coaching, charities]</li></ul>
<h2>Why I serve</h2>
<p>I have spent my life in service: in uniform, as an elected local official, and now as a neighbor in Hopkinton. For me, service means serving people. It means feeling their pain, and showing up when there is no one else around them \u2014 for people who feel helpless, overlooked or pushed down. That is who I want to stand with, and that is why I serve.</p>''')
page('issues','Issues','Issues Shaheen is following in Hopkinton, Holliston, Sherborn and Millis, and where the state comes in.','''<h1>Issues</h1><p>One issue from each town in the 8th Middlesex district, and the part the state plays in it. Shaheen is listening and learning; facts link to their sources.</p>
<article><h2>Hopkinton: safe heat and care for seniors</h2><h3>The issue</h3><p>Heating problems at Golden Pond Assisted Living in Hopkinton led the town Board of Health to schedule a public hearing with the facility in 2026, as the Hopkinton Independent reported.</p><h3>Where the state comes in</h3><p>Assisted living residences in Massachusetts are certified and overseen by the state, so families depend on state rules and inspections as well as local boards. [CONFIRM: state agency name and rule, from mass.gov]</p><h3>What Shaheen is doing</h3><p>[CONFIRM: for example, followed the Board of Health hearing]</p><h3>Sources</h3><ul class="list"><li>'''+a('https://hopkintonindependent.com/select-board-unanimously-approves-fy-27-town-budget/','Hopkinton Independent coverage (Golden Pond hearing listed under related stories)')+' [CONFIRM direct article link]'+'''</li><li>'''+a(OFFICIAL['hopkinton'],'Town of Hopkinton')+'''</li></ul></article><hr class="divider">
<article><h2>Holliston: a fair share of state school aid</h2><h3>The issue</h3><p>The Holliston School Committee told May 2026 Town Meeting that state aid (Chapter 70) has been shrinking as a share of the Holliston Public Schools budget. It estimated Chapter 70 would be about $0.9 million higher if the state had matched the town’s increases over the past 10 years.</p><h3>Where the state comes in</h3><p>Chapter 70 school aid is set by the Legislature in the state budget, so the formula and its funding are decided on Beacon Hill.</p><h3>What Shaheen is doing</h3><p>[CONFIRM]</p><h3>Sources</h3><ul class="list"><li>'''+a('https://targetfile.brightarrow.com/Attachments2/18593A891CE342D18F2D0909BB6D240F/HSC_-_Budget_Presentation_-_Updated__-_vFF_060038.pdf','Holliston School Committee FY2027 budget presentation (PDF)')+'''</li><li>'''+a('https://www.holliston.k12.ma.us/','Holliston Public Schools')+'''</li></ul></article><hr class="divider">
<article><h2>Sherborn: the property tax burden</h2><h3>The issue</h3><p>Sherborn’s average single-family tax bill was $20,018 in fiscal 2026, among the highest in the region, according to state Division of Local Services figures. [CONFIRM figure on the DLS website] That weighs hardest on seniors and others on fixed incomes.</p><h3>Where the state comes in</h3><p>Property tax limits (Proposition 2½), local aid and many tax relief programs for seniors and veterans are set by state law.</p><h3>What Shaheen is doing</h3><p>[CONFIRM]</p><h3>Sources</h3><ul class="list"><li>'''+a('https://ashlandmass.com/DocumentCenter/View/16405','Regional tax bill comparison citing DLS data (Town of Ashland, PDF)')+'''</li><li>'''+a(OFFICIAL['sherborn'],'Town of Sherborn (Assessor: tax relief programs)')+'''</li></ul></article><hr class="divider">
<article><h2>Millis: water we can count on</h2><h3>The issue</h3><p>Replacing the town’s water meters emerged as the top priority when the Millis Select Board accepted its capital plan in April 2026, and the town issued a water supply conservation notice in May 2026.</p><h3>Where the state comes in</h3><p>State drinking-water rules, water withdrawal permits and low-interest infrastructure loans shape what small towns can afford to fix.</p><h3>What Shaheen is doing</h3><p>[CONFIRM]</p><h3>Sources</h3><ul class="list"><li>'''+a('https://cpo.soar.com/articles/7939108/Massachusetts/Select-Board-accepts-capital-plan-watermeter-replacement-emerges-as-top-priority','Millis Select Board accepts capital plan; water-meter replacement top priority')+'''</li><li>'''+a('https://www.millisma.gov/finance-office','Town of Millis notices')+'''</li></ul></article>''')
page('help','Community help desk','Official resources for navigating Massachusetts agencies.','<h1>Community help desk</h1><p class="callout">Shaheen is not a state official. This page points you to the right office.</p><h2>Stuck with a state agency? Here’s who to contact.</h2><ul class="list"><li>'+a(OFFICIAL['rmv'],'Massachusetts RMV')+'</li><li>'+a(OFFICIAL['211'],'Massachusetts 211')+'</li><li>'+a(OFFICIAL['legislature'],'Find your State Representative through the Massachusetts Legislature')+'</li><li>'+a(OFFICIAL['hopkinton'],'Hopkinton Town Hall')+'</li><li>'+a(OFFICIAL['holliston'],'Holliston Town Hall')+'</li><li>'+a(OFFICIAL['sherborn'],'Sherborn Town Hall')+'</li><li>'+a(OFFICIAL['millis'],'Millis Town Hall')+'</li></ul><p>For emergencies, contact the appropriate emergency service, not this website.</p>')
page('district','The District','Hopkinton and the 8th Middlesex State House district: Hopkinton, Holliston, Sherborn and Precincts 2 and 3 of Millis.','<h1>The 8th Middlesex District</h1><p>Shaheen lives in <strong>Hopkinton</strong>, part of the 8th Middlesex district for the Massachusetts House of Representatives. The district covers Hopkinton, Holliston, Sherborn and Precincts 2 and 3 of Millis.</p><h2>Main towns</h2><div class="cards cards-2">'+''.join(f'<article class="card"><h2>{E(name)}</h2><p>{E(note)}</p><p>'+a(OFFICIAL[key],key.title()+' town website')+'</p></article>' for key,name,note in [('hopkinton','Hopkinton','Shaheen\u2019s hometown. Town meetings, local boards and resident services.'),('holliston','Holliston','Town meetings, local boards and resident services.')])+'</div><h2>Also in the district</h2><ul class="list"><li>'+a(OFFICIAL['sherborn'],'Sherborn town website')+'</li><li>'+a(OFFICIAL['millis'],'Millis town website')+' (Precincts 2 and 3 only)</li></ul><h2>Check your own district</h2><p class="help">District lines can change after redistricting, and only Precincts 2 and 3 of Millis are included. Enter your address in the official Find My Legislator tool to confirm your State Representative and State Senator.</p><ul class="list"><li>'+a(OFFICIAL['findleg'],'Find My Legislator (Massachusetts Legislature)')+'</li><li>'+a(OFFICIAL['state'],'Secretary of the Commonwealth: elections and voter information')+'</li></ul><p class="callout">Shaheen is not a state official. For help with a state agency, see the '+local('help','community help desk')+'.</p>')
page('contact','Contact','Contact Shaheen or report a local issue in Hopkinton, Holliston, Sherborn or Millis.','<h1>Contact Shaheen or report a local issue</h1><p>Ask a question, share an idea, or tell Shaheen about a problem in your town: a road, a school, a state agency, anything. Messages go straight to Shaheen, who reads every one. Please do not include sensitive personal records.</p>'+form('contact_form_endpoint',[NAME,EMAIL,TOWN,MSG]))
notes=json.loads((ROOT/'content/notes.json').read_text())
notes_html='<h1>Notes</h1><p>Short notes on town meetings, state bills and local news.</p><p>'+a('feed.xml','Subscribe via RSS',False)+'</p>'
for n in notes:
    notes_html+=f'<article class="card"><h2>{E(n["title"])}</h2><p class="muted">{E(n["date"])} · {E(n["town"])}</p><p>{E(n["body"])}</p></article><br>'
if not notes:notes_html+='<p>No posts published yet. [CONFIRM first post]</p>'
page('notes','Notes','Shaheen’s notes on MetroWest civic life.',notes_html)
if STAGE>=2:
    page('donate','Contribute','Official contribution portal and contribution information.','<h1>Contribute</h1><p>Contributions are processed by an external provider.</p><p>'+a(C['donation_url'],'Open contribution portal')+'</p><p class="callout">$1,000 per person per calendar year. No contributions from corporations, LLCs or partnerships. Massachusetts law requires us to ask your occupation and employer for gifts of $200 or more. [CONFIRM current OCPF rules before publication]</p>',2)
    page('involved','Get involved','Ways to participate and share your interests.','<h1>Get involved</h1>'+form('volunteer_form_endpoint',[NAME,EMAIL,PHONE,TOWN,('interests','Interests','interests','Choose the activity that interests you most.')],'Submit interest','Contact details remain private and are used for follow-up.')+'<h2>Request a lawn sign</h2>'+form('sign_form_endpoint',[NAME,EMAIL,TOWN,ADDRESS],'Request sign','Addresses are collected privately and never published.'),2)
    events=json.loads((ROOT/'content/events.json').read_text()); body='<h1>Events</h1>'
    for i,ev in enumerate(events):
        body+=f'<article class="card"><h2>{E(ev["title"])}</h2><p>{E(ev["date"])} · {E(ev["town"])}</p><p>{a(ev["map_url"],"Map and address")}</p><p>Accessibility: {E(ev.get("accessibility","[CONFIRM]"))}</p><p>{a("event-"+str(i)+".ics","Add to calendar",False)}</p></article><br>'
        dt=datetime.fromisoformat(ev['date'].replace('Z','+00:00')).astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        ics='BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Shaheen Arif//Events//EN\r\nBEGIN:VEVENT\r\nUID:event-'+str(i)+'@shaheenarif.com\r\nDTSTAMP:'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'\r\nDTSTART:'+dt+'\r\nSUMMARY:'+ev['title'].replace(',','\\,')+'\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n'
        (D/f'event-{i}.ics').write_text(ics)
    if not events:body+='<p>Events will appear here when details are confirmed.</p>'
    body+='<h2>RSVP</h2>'+form('rsvp_form_endpoint',[NAME,EMAIL,TOWN,('event','Event name','text','Enter the event you plan to attend.')],'RSVP','Used only for event coordination.')
    page('events','Events','Upcoming community events and RSVP information.',body,2)
    endorsements=json.loads((ROOT/'content/endorsements.json').read_text())
    if endorsements:page('endorsements','Endorsements','Published endorsements with permission.','<h1>Endorsements</h1>'+''.join(f'<p>{E(x["name"])} · {E(x["role"])} · {E(x["town"])}</p>' for x in endorsements),2)
    page('press','Press','Press resources and contact information.','<h1>Press</h1><h2>Short bio</h2><p>Shaheen Arif is a Hopkinton resident working in health care technology. [CONFIRM wording]</p><h2>Long bio</h2><p>[CONFIRM approved long bio]</p><h2>Photos</h2><p>[PHOTO NEEDED] High-resolution real portraits with download permission.</p><h2>Press contact</h2><p>[CONFIRM SITE EMAIL]</p><h2>Coverage</h2><p>[CONFIRM coverage links]</p>',2)
    page('priorities','Priorities','Issue priorities and proposed actions.','<h1>Priorities</h1><h2>Fair and respectful state services</h2><p>What I’ll do in the State House: [CONFIRM proposed actions]</p><h2>Issue 2 [CONFIRM]</h2><p>What I’ll do in the State House: [CONFIRM]</p><h2>Issue 3 [CONFIRM]</h2><p>What I’ll do in the State House: [CONFIRM]</p>',2)
if STAGE>=3:
    route=C['party_route']; eligibility='Registered voters in the district.' if route=='unenrolled' else f'Registered voters in the district who are {route} or unenrolled. [VERIFY WITH OFFICIAL ELECTIONS OFFICE]'
    page('nomination','Nomination papers','Information about signing nomination papers.','<h1>Nomination papers</h1><p><strong>Who can sign:</strong> '+E(eligibility)+'</p><p>Sign with your name and address exactly as you are registered to vote. Please don’t sign for anyone else.</p><p>'+a(OFFICIAL['state'],'Check voter registration at the Secretary of the Commonwealth')+'</p><h2>Signing opportunities</h2><p>'+local('events','See upcoming events')+'</p><h2>Signature progress</h2><progress max="'+E(C['signature_target'])+'" value="'+E(C['signature_count'])+'"></progress><p>'+E(C['signature_count'])+' of '+E(C['signature_target'])+' target signatures, manually updated.</p>',3)
    page('voter-info','Voter information','Official Massachusetts voter information resources.','<h1>Voter information</h1><p>For registration, registration status, voting by mail, early voting and official dates, use the '+a(OFFICIAL['state'],'Massachusetts Secretary of the Commonwealth elections resources')+'.</p><p>For local polling locations and procedures, contact your town clerk through the '+a(OFFICIAL['hopkinton'],'Hopkinton')+', '+a(OFFICIAL['holliston'],'Holliston')+', '+a(OFFICIAL['sherborn'],'Sherborn')+' or '+a(OFFICIAL['millis'],'Millis')+' municipal website.</p>',3)
    if route in ('democrat','republican'):page('primary','Primary','Primary election resources.','<h1>Primary</h1><p>Party route: '+E(route.title())+'</p><p>Official registration and election details: '+a(OFFICIAL['state'],'Secretary of the Commonwealth')+'</p>',3)
    page('debates','Debates and forums','Public debates and community forums.','<h1>Debates and forums</h1><p>[CONFIRM event dates, official links and recordings]</p>',3)
    page('record','Setting the record straight','Factual corrections with supporting sources.','<h1>Setting the record straight</h1><p>Corrections will be factual, sourced and respectful.</p><p>[CONFIRM corrections and primary sources]</p>',3)
if STAGE>=4:
    page('vote-plan','Make a plan to vote','Official resources and printable voting checklist.','<h1>Make a plan to vote</h1><p>Find official early voting, mail-in voting and polling place information: '+a(OFFICIAL['state'],'Massachusetts elections website')+'</p><h2>Printable checklist</h2><ul><li>Check registration status.</li><li>Find your official polling location.</li><li>Review available voting methods.</li><li>Check official dates and requirements.</li><li>Make a transportation and accessibility plan if needed.</li></ul><button type="button" onclick="window.print()">Print checklist</button>',4)
    page('shifts','Final-weekend shifts','Sign up for available shifts.','<h1>Final-weekend and Election Day shifts</h1><p>[CONFIRM shift schedule]</p>'+form('volunteer_form_endpoint',[NAME,EMAIL,PHONE,TOWN,('message','Availability','message','Enter preferred day and time.')],'Submit availability','Used only for shift coordination.'),4)
    page('videos','Videos','Captioned community video clips.','<h1>Videos</h1><p>[CONFIRM captioned YouTube video links before publishing]</p>',4)
    page('election-night','Election night','Thank you and official election results.','<h1>Thank you</h1><p>Thank you for taking part in your community.</p><p>For official results, visit '+a(OFFICIAL['state'],'the Secretary of the Commonwealth')+'.</p>',4)
if STAGE>=5:
    outcome=C['election_outcome']; assert outcome in ('pending','elected','not_elected')
    text='Thank you for being part of this effort.'
    if outcome=='elected':text+=' Official constituent services will be provided through a separate official channel, not this website.'
    if outcome=='not_elected':text+=' This site will continue as a civic information resource.'
    page('thank-you','Thank you','A note of thanks from Shaheen.',f'<h1>Thank you</h1><p>{E(text)}</p>',5)
MODULES={'survey':('Community survey','What is the number one issue in your town?'), 'bill_explainers':('State bill explainers','Plain-language explainers with official bill sources.'),'newsletter_archive':('Newsletter archive','Previous local updates.'),'business_spotlight':('Main Street spotlight','Local business profiles published with written consent.'),'gallery':('Community photo gallery','Real community photos with permission.'),'town_pages':('Town pages','Local resources by town.'),'ask_shaheen':('Ask Shaheen','Questions and answers published with consent.')}
for key,(title,desc) in MODULES.items():
    if C['modules'].get(key):
        body=f'<h1>{E(title)}</h1><p>{E(desc)}</p><p>[CONFIRM content and permissions before publication]</p>'
        if key=='survey':body+=form('survey_form_endpoint',[TOWN,('message','Top issue','message','Describe one issue. Do not include personal information.')],'Submit response','Only aggregated totals may be published.')
        if key=='bill_explainers':body+='<p>'+a(OFFICIAL['legislature'],'Massachusetts Legislature')+'</p>'
        if key=='town_pages':body+=''.join(f'<h2>{E(t)}</h2><p>[CONFIRM local issues and events]</p>' for t in ['Hopkinton','Holliston','Sherborn','Millis'])
        page(key.replace('_','-'),title,desc,body)
# Multilingual stub intentionally not published without translations.
NAV=['index','about','district','issues','notes','help','contact']
if STAGE>=2:NAV+=['priorities','events','involved','donate','press']
if STAGE>=3:NAV+=['nomination','voter-info']+(['primary'] if 'primary' in P else [])+['debates','record']
if STAGE>=4:NAV+=['vote-plan','shifts','videos','election-night']
if STAGE>=5:NAV+=['thank-you']
NAV+=list(k for k in P if k not in NAV and k not in ('endorsements',))
if 'endorsements' in P:NAV.append('endorsements')
if STAGE==5 and C['election_outcome']=='not_elected':NAV=['index','about','district','issues','notes','help','contact','thank-you']
SOCIAL_NAMES=[('facebook','Facebook'),('x','X (Twitter)'),('instagram','Instagram'),('linkedin','LinkedIn')]
# Brand icons: Font Awesome Free 6.7.2 (https://fontawesome.com, icons licensed CC BY 4.0), inlined so no outside requests.
SOCIAL_ICONS={
    'facebook':('0 0 320 512','M80 299.3V512H196V299.3h86.5l18-97.8H196V166.9c0-51.7 20.3-71.5 72.7-71.5c16.3 0 29.4 .4 37 1.2V7.9C291.4 4 256.4 0 236.2 0C129.3 0 80 50.5 80 159.4v42.1H14v97.8H80z'),
    'x':('0 0 512 512','M389.2 48h70.6L305.6 224.2 487 464H345L233.7 318.6 106.5 464H35.8L200.7 275.5 26.8 48H172.4L272.9 180.9 389.2 48zM364.4 421.8h39.1L151.1 88h-42L364.4 421.8z'),
    'instagram':('0 0 448 512','M224.1 141c-63.6 0-114.9 51.3-114.9 114.9s51.3 114.9 114.9 114.9S339 319.5 339 255.9 287.7 141 224.1 141zm0 189.6c-41.1 0-74.7-33.5-74.7-74.7s33.5-74.7 74.7-74.7 74.7 33.5 74.7 74.7-33.6 74.7-74.7 74.7zm146.4-194.3c0 14.9-12 26.8-26.8 26.8-14.9 0-26.8-12-26.8-26.8s12-26.8 26.8-26.8 26.8 12 26.8 26.8zm76.1 27.2c-1.7-35.9-9.9-67.7-36.2-93.9-26.2-26.2-58-34.4-93.9-36.2-37-2.1-147.9-2.1-184.9 0-35.8 1.7-67.6 9.9-93.9 36.1s-34.4 58-36.2 93.9c-2.1 37-2.1 147.9 0 184.9 1.7 35.9 9.9 67.7 36.2 93.9s58 34.4 93.9 36.2c37 2.1 147.9 2.1 184.9 0 35.9-1.7 67.7-9.9 93.9-36.2 26.2-26.2 34.4-58 36.2-93.9 2.1-37 2.1-147.8 0-184.8zM398.8 388c-7.8 19.6-22.9 34.7-42.6 42.6-29.5 11.7-99.5 9-132.1 9s-102.7 2.6-132.1-9c-19.6-7.8-34.7-22.9-42.6-42.6-11.7-29.5-9-99.5-9-132.1s-2.6-102.7 9-132.1c7.8-19.6 22.9-34.7 42.6-42.6 29.5-11.7 99.5-9 132.1-9s102.7-2.6 132.1 9c19.6 7.8 34.7 22.9 42.6 42.6 11.7 29.5 9 99.5 9 132.1s2.7 102.7-9 132.1z'),
    'linkedin':('0 0 448 512','M100.28 448H7.4V148.9h92.88zM53.79 108.1C24.09 108.1 0 83.5 0 53.8a53.79 53.79 0 0 1 107.58 0c0 29.7-24.1 54.3-53.79 54.3zM447.9 448h-92.68V302.4c0-34.7-.7-79.2-48.29-79.2-48.29 0-55.69 37.7-55.69 76.7V448h-92.78V148.9h89.08v40.8h1.3c12.4-23.5 42.69-48.3 87.88-48.3 94 0 111.28 61.9 111.28 142.3V448z'),
}
SOC=C.get('social',{})
for key,_ in SOCIAL_NAMES:
    if SOC.get(key):assert SOC[key].startswith('https://'),f'social.{key} must be an https:// URL'
def social_links(cls):
    # Blank URLs in config/site.json "social" show as dimmed "coming soon" icons, never as dead links.
    items=''
    for key,label in SOCIAL_NAMES:
        vb,d=SOCIAL_ICONS[key];svg=f'<svg viewBox="{vb}" aria-hidden="true" focusable="false"><path d="{d}"/></svg>'
        url=SOC.get(key,'')
        items+='<li>'+(f'<a class="social-icon si-{key}" href="{E(url)}" target="_blank" rel="noopener noreferrer" aria-label="{E(label)}" title="{E(label)}">{svg}</a>' if url else f'<span class="social-icon si-{key} is-soon" role="img" aria-label="{E(label)}: coming soon" title="{E(label)}: coming soon">{svg}</span>')+'</li>'
    return f'<!-- Social icons: Font Awesome Free, CC BY 4.0 --><ul class="social {cls}" aria-label="Social media">{items}</ul>'
# Dropdown groups: a group shows only the pages enabled for this stage; one page shows as a plain link.
GROUPS=[('About',['about','district','press','endorsements']),('News',['notes','events','videos','debates','record']),('Priorities',['issues','priorities']),('Resources',['help','voter-info','vote-plan'])]
def nav_link(k,slug):
    link=a('index.html' if k=='index' else k+'.html',P[k][0],False)
    return link.replace('<a ','<a aria-current="page" ',1) if k==slug else link
def build_nav(slug):
    out,done='',set()
    for k in NAV:
        if k in done:continue
        group=next(((label,[m for m in members if m in NAV]) for label,members in GROUPS if k in members),None)
        if group and len(group[1])>1:
            label,members=group; done.update(members); gid='sub-'+label.lower()
            cur=' class="sub-toggle current"' if slug in members else ' class="sub-toggle"'
            out+=f'<li class="has-sub"><button type="button"{cur} aria-expanded="false" aria-controls="{gid}">{E(label)}</button><ul class="submenu" id="{gid}">'+''.join(f'<li>{nav_link(m,slug)}</li>' for m in members)+'</ul></li>'
        else:
            done.add(k); out+=f'<li>{nav_link(k,slug)}</li>'
    return out
for slug,(title,desc,body,minstage) in P.items():
    if slug not in NAV and slug!='index':continue
    nav=build_nav(slug)
    footer='<p>Accessibility: We aim for an accessible site. For assistance, use our '+local('contact','contact form')+'.</p>'
    if STAGE>=2:footer+=f'<p>Paid for by the {E(C["committee_name"])}</p>'
    banner=''
    if STAGE==4 and slug=='index':banner='<div class="callout"><strong>Election Day information: check the official state source.</strong> '+a(OFFICIAL['state'],'Find your polling place')+'</div>'
    schema={'@context':'https://schema.org','@type':'Person','name':'Shaheen Arif','url':C['site_url'],'homeLocation':{'@type':'Place','name':'Hopkinton, Massachusetts'}}
    canonical=C['site_url'].rstrip('/')+'/'+('' if slug=='index' else slug+'.html')
    analytics=''
    if C.get('cloudflare_analytics_token'):analytics='<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='+E(json.dumps({'token':C['cloudflare_analytics_token']}))+'></script>'
    document=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} | Shaheen Arif</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{E(canonical)}"><meta property="og:title" content="{E(title)} | Shaheen Arif"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{E(canonical)}"><!-- [PHOTO NEEDED] Set og:image after a real, approved photo is available. --><link rel="stylesheet" href="assets/site.css"><link rel="alternate" type="application/rss+xml" title="Shaheen Arif Notes" href="feed.xml"><script type="application/ld+json">{json.dumps(schema).replace('<','\\u003c')}</script>{analytics}</head><body><a class="skip" href="#main">Skip to main content</a><header class="site-header"><div class="social-strip"><div class="wrap">{social_links("social-header")}</div></div><div class="wrap topbar"><a class="brand" href="index.html">Shaheen Arif</a><button class="menu-toggle" type="button" aria-controls="primary-nav" aria-expanded="false">Menu</button><nav id="primary-nav" aria-label="Primary navigation"><ul>{nav}</ul></nav></div></header><main id="main">{banner}{body if slug=='index' else '<section class="section wrap">'+body+'</section>'}</main><footer><div class="wrap footer-row"><div><strong>Shaheen Arif</strong><p>Hopkinton, Massachusetts</p>{footer}</div><div>{local('contact','Contact')} · {local('notes','Notes')} · {local('district','The District')}{social_links('social-footer')}</div></div></footer><script src="assets/site.js" defer></script></body></html>'''
    (D/('index.html' if slug=='index' else slug+'.html')).write_text(document)
urls=[C['site_url'].rstrip('/')+'/'+('' if p.name=='index.html' else p.name) for p in D.glob('*.html')]
(D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml(u)+'</loc></url>' for u in urls)+'</urlset>')
(D/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+C['site_url'].rstrip('/')+'/sitemap.xml\n')
items=''.join(f'<item><title>{xml(n["title"])}</title><description>{xml(n["body"])}</description><link>{xml(C["site_url"].rstrip("/")+"/notes.html")}</link><pubDate>{datetime.fromisoformat(n["date"]).strftime("%a, %d %b %Y 00:00:00 +0000")}</pubDate></item>' for n in notes)
(D/'feed.xml').write_text('<?xml version="1.0"?><rss version="2.0"><channel><title>Shaheen Arif Notes</title><link>'+xml(C['site_url'])+'</link><description>Local civic notes</description>'+items+'</channel></rss>')
print('Built stage',STAGE,'with',len(list(D.glob('*.html'))),'pages')
