"""Audit-driven content, honest approval gates and a shorter admissions journey."""
import json
import os
from html import escape as e
from pathlib import Path
from urllib.parse import urlsplit, urlencode

CONFIG = json.loads((Path(__file__).parent / 'site_content.json').read_text())

def secure_url(value):
    try:
        u = urlsplit(value)
        return u.scheme == 'https' and bool(u.hostname) and not u.username and not u.password
    except (ValueError, TypeError):
        return False

def link(text, href, primary=False):
    return f'<a class="btn {"primary" if primary else "secondary"}" href="{e(href, quote=True)}">{e(text)}</a>'

def intro(kicker, title, text):
    return f'<div class="section-head"><span class="eyebrow">{e(kicker)}</span><h2>{e(title)}</h2><p>{e(text)}</p></div>'

def programme_cards(compact=False):
    return f'''<section class="shell section audit-programmes" id="programmes" aria-labelledby="programme-heading"><div class="audit-heading-row"><div><span class="eyebrow">GLOBAL ONLINE LEARNING PLATFORM</span><h2 id="programme-heading">One campus. Two focused learning paths.</h2></div><p>Personal academic support and Quran learning, with a clear conversation about your goals, teacher match and next step.</p></div><div class="audit-programme-grid"><article class="audit-programme-card audit-academic" data-studio-card><div class="audit-programme-icon" aria-hidden="true">Aa + π</div><span class="eyebrow">ACADEMIC EDUCATION</span><h3>School learning, made personal.</h3><p>Explore maths, English, sciences and more. Bring your school year, curriculum and a recent question.</p><ul><li>Primary through higher secondary enquiries</li><li>Curriculum and exam-board discussion</li><li>A plan around the learner’s starting point</li></ul>{link('Explore academics','/academics/',True)}</article><article class="audit-programme-card audit-quran" data-studio-card><div class="audit-programme-icon" aria-hidden="true">ا ب ت</div><span class="eyebrow">AL-HUDA QURAN ACADEMY</span><h3>Read with care. Learn with meaning.</h3><p>A dedicated Quran and Islamic learning path within Future Cloud Campus. English guidance, with Arabic preserved for recitation.</p><ul><li>Qaida, Nazra, Tajweed and Islamic Studies</li><li>Discuss memorisation and Tafsir pathways</li><li>Books, charts and practice in a separate library</li></ul>{link('Explore Quran learning','/quran-education/',True)}</article></div></section>'''

def process_section():
    steps = [('Share your starting point','Tell us the programme, age or grade and the family’s country. Admissions can discuss your goals.'),('Agree the teacher match','Confirm subject experience, teaching language, lesson timing and the details of your quote.'),('Start with a learning plan','Agree a baseline, a manageable next goal and what practice between lessons will look like.'),('Review the next step','Discuss lesson feedback, progress checkpoints and how parent updates will be shared.')]
    return '<section class="shell section audit-process">'+intro('HOW IT WORKS','A clear path, from first question to next step.','One conversation at a time. A demo request is followed by confirmation of availability and practical arrangements.')+'<ol class="audit-roadmap">'+''.join(f'<li><span class="audit-step-dot" aria-hidden="true"></span><h3>{e(t)}</h3><p>{e(p)}</p></li>' for t,p in steps)+'</ol>'+link('Book a Free Demo','/book-a-demo/',True)+'</section>'

def teacher_teaser():
    return '<section class="shell section audit-teacher-teaser">'+intro('TEACHER MATCHING','Start with the right questions.','Your school course, learning goals and timetable guide the matching conversation. Ask to see the teacher’s relevant qualifications and experience before agreeing on lessons.')+'<div class="audit-facts"><span>Subject & curriculum fit</span><span>Teaching language & approach</span><span>Confirmed availability</span></div><div class="hero-actions">'+link('How teacher matching works','/tutors/',True)+link('Learning & progress','/progress/')+'</div></section>'

def teacher_directory(button=None):
    from enhancements import TUTORS, tutor_cards
    if TUTORS:
        listing=tutor_cards()
    else:
        subjects=[('Mathematics','/mathematics/'),('English','/english/'),('Science','/science/'),('Chemistry','/chemistry/'),('Physics','/physics/'),('Biology','/biology/'),('Computer & IT','/computer-it/'),('Quran foundations','/noorani-qaida/')]
        listing='<div class="audit-subject-match-grid">'+''.join(f'<a class="audit-mini-card" href="{u}"><span class="eyebrow">LEARNING FOCUS</span><h3>{t}</h3><span>Explore the subject and discuss a match</span></a>' for t,u in subjects)+'</div>'
    return '<section class="shell section audit-page-intro"><span class="eyebrow">OUR TEACHERS & MATCHING</span><h1>A thoughtful match.<br>A clear starting point.</h1><p>Discuss your child’s subject, curriculum and learning needs. Confirm the proposed teacher’s credentials, approach and practical availability before enrolling.</p>'+link('Discuss a teacher match','/book-a-demo/',True)+'</section><section class="shell section">'+intro('FIND THE RIGHT SUPPORT','Begin with the learning need.','Choose a learning focus, then ask about a teacher’s subject experience, approach and availability.')+listing+'</section>'+process_section()

def feedback_guidance():
    items=[('A specific learning goal','What can the learner explain or attempt independently now? What needs another example?'),('A useful parent update','Discuss the recent topic, practice completed, next focus and any questions for the teacher.'),('A conversation with permission','Families can share feedback privately through the contact form. Public testimonials are published only with approval.')]
    return '<div class="audit-feedback-grid">'+''.join(f'<article class="audit-mini-card"><h3>{e(t)}</h3><p>{e(p)}</p></article>' for t,p in items)+'</div><p class="audit-footnote">Have feedback to share? Contact the team to discuss your learning experience.</p>'+link('Share feedback or ask a question','/contact/')

def leadership_section():
    leader=CONFIG.get('leadership',{})
    name=leader.get('name','Khawaja Tahir Shafiq Wani')
    photo=leader.get('photo','')
    image=f'<img src="{e(photo,quote=True)}" alt="{e(name,quote=True)}" width="640" height="640" loading="lazy">' if leader.get('photo_approved') is True and photo.startswith('/assets/') and '..' not in photo else '<div class="audit-leadership-mark" aria-label="Future Cloud Campus brand mark"><img src="/assets/fcc-symbol.png" alt="" width="180" height="180" loading="lazy"></div>'
    message=leader.get('message','') if leader.get('message_approved') is True else ''
    copy=f'<blockquote>{e(message)}</blockquote>' if message else '<p>FCC’s stated learning approach brings school support, Quran learning and independent resources together. The practical focus is on clear goals, patient explanations and purposeful practice.</p><p>Before enrolment, families should have a clear discussion about the teacher, timetable, learning plan, progress feedback and fees.</p>'
    return f'<section class="shell section audit-leadership" id="ceo-message"><aside>{image}<h3>{e(name)}</h3><p>Chief Executive Officer<br>Future Cloud Campus</p></aside><div><span class="eyebrow">LEADERSHIP & PURPOSE</span><h2>A personal approach.<br>A clear responsibility.</h2>{copy}{link("Explore the learning approach","/how-it-works/")}</div></section>'

def approved_plans(kind):
    result=[]
    for p in CONFIG.get('approved_pricing',{}).get(kind,[]):
        if p.get('approved') is True and all(p.get(k) for k in ('name','price','currency','billing','duration','lessons','terms')):
            result.append(p)
    return result

def pricing_body():
    cards=[]
    for kind,title,description in [('academics','Academic tutoring','A quote based on subject, school stage, curriculum, lesson length and the number of sessions.'),('quran','AL-Huda Quran Academy','A separate quote for Quran learning, based on the learner’s starting level, programme and agreed class rhythm.')]:
        plans=approved_plans(kind)
        plan_html=''.join(f'<div class="audit-approved-price"><h3>{e(p["name"])}</h3><p><strong>{e(p["currency"])} {e(str(p["price"]))}</strong> · {e(p["billing"])}</p><dl><dt>Session length</dt><dd>{e(p["duration"])}</dd><dt>Classes</dt><dd>{e(p["lessons"])}</dd><dt>Terms</dt><dd>{e(p["terms"])}</dd></dl></div>' for p in plans)
        if not plan_html:plan_html='<p class="audit-quote-label">Request a personal quote</p><p>Fees and availability are confirmed before you agree to a plan. No payment is taken on this website.</p>'
        cards.append(f'<article class="audit-programme-card audit-{kind}" id="{kind}-pricing"><span class="eyebrow">{e(title)}</span><h2>{e(title)}</h2><p>{e(description)}</p>{plan_html}{link("Discuss "+("academic" if kind=="academics" else "Quran")+" fees","/book-a-demo/?"+urlencode({"programme":kind}),True)}</article>')
    return '<section class="shell section audit-pricing">'+intro('CLEAR PRICING','Two programmes. A quote that fits.','Academic tutoring and Quran education are quoted separately. Confirm lesson frequency, duration and currency before choosing a plan.')+'<div class="audit-programme-grid">'+''.join(cards)+'</div></section><section class="shell section">'+intro('BEFORE YOU ENROL','Know exactly what you are agreeing to.','Your written quote should settle the following details before a paid lesson begins.')+'<div class="audit-checklist"><span>Currency & total fee</span><span>Billing cycle</span><span>Session duration</span><span>Number of classes</span><span>Demo arrangements</span><span>Cancellation & makeup terms</span><span>Teaching platform & time zone</span><span>Progress review arrangements</span></div><div class="hero-actions">'+link('Book a Free Demo','/book-a-demo/',True)+link('Request a custom package','/custom-package/')+'</div></section>'

def pricing_preview():
    return '<section class="shell section audit-pricing-preview">'+intro('PLANS & FEES','A clear quote before you commit.','Discuss academic tutoring and Quran learning separately, then confirm session length, fees, currency and lesson arrangements.')+'<div class="hero-actions">'+link('Academic pricing','/pricing/#academics-pricing',True)+link('Quran pricing','/pricing/#quran-pricing')+'</div></section>'

def contact_channels():
    a=CONFIG.get('admissions',{});items=[]
    for key,label in [('email','Email FCC admissions'),('quran_email','Email Al-Huda Quran Academy')]:
        email=a.get(key,'')
        if email and '\n' not in email and '@' in email:items.append(link(label,'mailto:'+email))
    phone=a.get('phone','')
    if phone and phone.startswith('+') and phone[1:].isdigit():items.append(link(a.get('phone_display',phone),'tel:'+phone))
    whatsapp=CONFIG.get('socials',{}).get('whatsapp',{})
    if whatsapp.get('verified') is True and secure_url(whatsapp.get('url','')) and (urlsplit(whatsapp['url']).hostname or '').lower() in ('wa.me','api.whatsapp.com','www.whatsapp.com','whatsapp.com'):
        items.append('<a class="btn secondary" data-whatsapp href="'+e(whatsapp['url'],quote=True)+'" target="_blank" rel="noopener noreferrer">WhatsApp admissions</a>')
    return '<div class="hero-actions audit-contact-channels">'+''.join(items)+'</div>' if items else ''

def verified_erp():
    p=CONFIG.get('erp',{})
    return p.get('url','') if p.get('verified') is True and secure_url(p.get('url','')) else ''

def enquiry_form(kind='demo'):
    contact=kind=='contact'
    programmes=[('academics','Academic tutoring'),('quran','Quran learning'),('islamic-studies','Islamic Studies'),('general','General enquiry')]
    countries=['United Kingdom','United States','Canada','Ireland','Pakistan','United Arab Emirates','Saudi Arabia','Qatar','Oman','Australia','New Zealand','Other']
    topic='What can we help with?' if contact else 'Programme'
    message='<label class="audit-field-wide">'+('Your question *' if contact else 'Anything you would like us to know? <span>(optional)</span>')+f'<textarea name="message" rows="4" maxlength="1200" {"required minlength=10" if contact else ""} placeholder="Please avoid sharing private student records or medical information."></textarea></label>'
    return f'''<section class="shell section audit-enquiry-layout" id="contact-form"><div><span class="eyebrow">{'CONTACT & SUPPORT' if contact else 'YOUR FIRST CONVERSATION'}</span><h1>{'Let’s talk about<br>the next step.' if contact else 'A good start.<br>One simple enquiry.'}</h1><p>{'Ask about lessons, a quote or learning support.' if contact else 'Share a few parent or guardian details. A demo request is not a confirmed appointment; timing and teacher availability are agreed afterwards.'}</p><ol class="audit-enquiry-steps"><li>Share the learning need</li><li>Discuss a suitable match</li><li>Confirm the next step</li></ol>{contact_channels()}<p class="audit-small">Adult parent, guardian or adult learner details only. No student name, date of birth or document upload is required.</p></div><div class="audit-form-panel"><div class="audit-connection" data-enquiry-connection role="status">Checking enquiry availability…</div><form data-enquiry-form data-enquiry-kind="{kind}" novalidate><fieldset data-enquiry-fields disabled><legend class="sr-only">{'Contact enquiry' if contact else 'Free demo enquiry'}</legend><div class="audit-field-grid"><label>Parent / guardian name *<input name="name" required autocomplete="name" maxlength="100" placeholder="Your full name"></label><label>WhatsApp / phone number *<input name="phone" type="tel" required autocomplete="tel" maxlength="30" placeholder="Include country code, e.g. +44…"></label><label>{topic} *<select name="programme" required><option value="">Choose a programme</option>{''.join(f'<option value="{v}">{t}</option>' for v,t in programmes)}</select></label><label>Country *<select name="country" required><option value="">Choose a country</option>{''.join(f'<option>{e(c)}</option>' for c in countries)}</select></label><label>Student age or grade {'<span>(optional)</span>' if contact else '*'}<input name="level" {'required' if not contact else ''} maxlength="60" placeholder="e.g. Year 8 or age 10"></label><label>Email address <span>(optional)</span><input name="email" type="email" autocomplete="email" maxlength="160" placeholder="parent@example.com"></label>{message}<details class="audit-field-wide audit-optional-fields"><summary>Timing or referral details <span>(optional)</span></summary><label>Your time zone<input name="timezone" maxlength="80" data-timezone placeholder="e.g. Europe/London"></label><label>Preferred local time<input name="availability" maxlength="120" placeholder="e.g. Tuesday after 5 pm"></label><label>Referral code<input name="referral" maxlength="40" autocomplete="off"></label></details></div><label class="consent-field"><input type="checkbox" name="consent" required><span>I am an adult parent, guardian or adult learner. I have read the <a href="/privacy/">privacy information</a> and agree to be contacted about this enquiry.</span></label><div class="form-trap" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div><div class="audit-form-error" data-enquiry-error role="alert" tabindex="-1" hidden></div><button type="submit" class="btn primary" data-enquiry-submit>{'Send enquiry' if contact else 'Request my free demo'}</button><p class="audit-small">Your details are sent only when the enquiry connection is active. Please do not submit card details or private student records.</p></fieldset></form><div class="audit-form-success" data-enquiry-success role="status" tabindex="-1" hidden><span class="eyebrow">ENQUIRY RECORDED</span><h2>Thank you for getting in touch.</h2><p>Your reference: <strong data-enquiry-reference></strong></p><p>A demo time or enrolment is confirmed separately. Keep your reference for a follow-up.</p>{link('Explore learning programmes','/academics/')}</div><noscript><p>JavaScript is required to check the connection and submit this form securely. Use an official contact option if one is listed above.</p></noscript></div></section>'''

def public_config():
    a=CONFIG.get('admissions',{})
    endpoint=a.get('endpoint','') if a.get('privacy_reviewed') and secure_url(a.get('endpoint','')) else ''
    if os.environ.get('FCC_HOSTING_INTAKE')=='1':endpoint='../api/enquiries.php'
    return {'endpoint':endpoint,'analytics_enabled':CONFIG.get('analytics',{}).get('approved') is True,'privacy_version':'2026-12-16','portal':verified_portal()}

def verified_portal():
    p=CONFIG.get('portal',{})
    return p.get('url','') if p.get('verified') is True and secure_url(p.get('url','')) else ''

COURSES={
 'noorani-qaida':('Noorani Qaida','Beginners learning Arabic letters and the first reading foundations.',['Recognise Arabic letter forms','Practise short and long vowels','Join sounds into simple reading exercises','Review pronunciation with guided practice']),
 'quran-reading':('Quran Nazra','Learners who can recognise letters and are ready to build reading fluency.',['Read short passages at a suitable pace','Notice common pronunciation corrections','Apply practised Tajweed rules while reading','Build consistency through reviewed practice']),
 'tajweed':('Tajweed & Makharij','Readers who want focused guidance on articulation and recitation rules.',['Discuss the learner’s current recitation','Practise letter articulation with examples','Apply selected recitation rules in context','Return to difficult sounds and review progress']),
 'quran-translation':('English Translation','Learners seeking age-appropriate discussion of Quranic meanings alongside Arabic reading.',['Read selected English meanings','Relate the discussion to the Arabic passage','Keep a list of questions for the teacher','Distinguish translation from the original Arabic Quran']),
 'islamic-studies':('Islamic Studies','Learners exploring foundational Islamic knowledge in age-appropriate language.',['Explore faith, worship and character topics','Practise relevant duas and daily learning','Discuss examples appropriate to the learner','Review a small number of clear learning goals']),
 'hifz':('Hifz-ul-Quran','An enquiry pathway for learners ready to discuss memorisation, prior reading and a revision routine.',['Discuss reading readiness with a teacher','Agree a realistic memorisation target','Balance new learning with regular revision','Review recall and adjust the practice plan']),
 'quran-tafsir':('Translation & Tafsir discussion','An enquiry pathway for age-appropriate study with a suitably qualified teacher.',['Discuss prior knowledge and learning goals','Explore selected meanings with guidance','Record questions for a qualified teacher','Agree suitable reading and review activities'])
}

def course_brief(slug):
    title,audience,outcomes=COURSES[slug]
    return '<section class="shell section audit-course-brief">'+intro('YOUR LEARNING PLAN',title+' with a clear next step.',audience)+'<div class="audit-course-grid"><article class="audit-mini-card"><h3>Learning goals to discuss</h3><ul>'+''.join('<li>'+e(x)+'</li>' for x in outcomes)+'</ul></article><article class="audit-mini-card"><h3>How a lesson is planned</h3><p>Start with a short baseline discussion, work through a focused example, practise with guidance and agree a manageable next step.</p><p>Confirm teaching language, starting level, lesson duration and weekly schedule during the demo conversation.</p></article><article class="audit-mini-card"><h3>Parent updates & review</h3><p>Ask how lesson notes, weekly objectives and progress checkpoints will be shared. Agree a review rhythm before enrolling.</p><p>No fixed completion date or guaranteed outcome is promised.</p></article></div><div class="hero-actions">'+link('Book a Free Demo','/book-a-demo/?programme=quran&course='+slug,True)+link('Quran pricing','/pricing/#quran-pricing')+link('Open resource collections','/quran-resources/')+'</div></section>'

def learning_hub():
    portal=verified_portal()
    entry=link('Open parents portal',portal,True) if portal else '<p>Portal access is shared with enrolled families through an official admissions or academic-support channel. There is no public student-data login form on this website.</p>'+link('Ask about learning access','/contact/',True)
    if verified_erp(): entry += '<div class=hero-actions>'+link('Staff ERP sign-in',verified_erp())+'</div><p class=audit-small>Parents use the parents portal. The ERP is for authorised staff; access permissions are managed by the portal.</p>'
    items=[('Learning plan','Agree a baseline, current goal and the next practice activity.'),('Attendance & lesson notes','Ask how completed classes and lesson feedback will be recorded.'),('Parent conversations','Confirm the format and frequency of parent updates with the teaching team.'),('Reviews & evaluations','Agree what will be reviewed, who will review it and how results will be discussed.')]
    return '<section class="shell section audit-page-intro"><span class="eyebrow">FOR ENROLLED FAMILIES</span><h1>Learning continues<br>beyond the lesson.</h1><p>Keep learning goals, practical arrangements and feedback in one clear conversation.</p>'+entry+'</section><section class="shell section"><div class="audit-feedback-grid">'+''.join('<article class="audit-mini-card"><h2>'+t+'</h2><p>'+p+'</p></article>' for t,p in items)+'</div><aside class="audit-callout"><h2>Keep student information private.</h2><p>Use the approved, authenticated learning platform for individual reports, recordings and invoices. Do not post private student information in public comments or general messaging groups.</p></aside></section>'

POLICY_CONTENT={
 'privacy':('Privacy information',[('The current website','The GitHub review website does not have an active enquiry connection unless one is explicitly enabled. Browser preferences are stored on your device. No advertising tags are loaded by default.'),('When an enquiry connection is active','The form requests adult contact details, programme, country and age or grade. Optional notes and timing details help handle the request. Do not send a student’s full name, birth date, health records, identity documents or payment-card details.'),('How a request is handled','On configured PHP hosting, the request is validated and recorded in a private admissions store outside the website folder. The admissions team can use an approved notification or CRM connection to follow up. A request does not book a lesson or create a student account.'),('Consent and browser preferences','The form requires an adult enquiry consent. Optional analytics requires a separate browser choice; refusing analytics does not prevent an enquiry. Preferences can be changed using Privacy preferences in the footer.'),('Controller, retention and requests','The operator must publish the approved legal controller, contact route, vendor disclosures and retention period before enabling collection. Use an official contact channel when one is listed to ask about access, correction or deletion. This page does not establish a legal basis or replace the operator’s approved privacy notice.')]),
 'cookies':('Cookies & preferences',[('Necessary storage','The website can remember motion and browser-consent preferences locally. Configured enquiry hosting uses a short-lived, secure session cookie to protect form submissions. It does not create a student tracking profile.'),('Optional measurement','Optional measurement stays off until it has been approved and you choose Allow. Only a small set of non-identifying interaction events is exposed to an approved integration. Form values and Quran-programme details are not analytics payloads.'),('Your choice','Use Privacy preferences in the footer to allow or refuse optional measurement. You can withdraw a choice at any time. Browser storage controls can also clear the saved preference.')]),
 'terms':('Before enrolment',[('A request is a first step','A demo enquiry is a request for a conversation. The teacher, schedule and any paid service are confirmed separately.'),('Your written agreement','Before paying, ask for the provider’s approved identity, service scope, timetable, currency, fees, billing cycle and support route. Confirm the teaching platform and who should attend an introductory session.'),('Using learning resources','Keep original publisher credits and use learning material within the permissions of its publisher. Resource availability does not imply accreditation or a guaranteed outcome.'),('Changes and questions','Confirm the approved process for timetable changes, missed lessons, cancellation and complaints. Binding service terms must be approved by the operator before accepting enrolments or payments.')]),
 'refund-cancellation':('Refunds & cancellation',[('Before you pay','Ask for written cancellation, rescheduling and refund terms with your quote. The website does not take payments.'),('Details to confirm','Confirm the required notice period, how missed or late lessons are handled, eligibility for any makeup session, refund calculation and the route for a request.'),('No assumed entitlement','No universal refund percentage or deadline is claimed here. The operator must approve and publish the actual policy before paid enrolment.')]),
 'attendance-makeup':('Attendance & makeup lessons',[('Agree the routine','Confirm the lesson time zone, joining method, lateness procedure and what happens if a teacher or learner cannot attend.'),('Discuss a change','Ask which support channel to use, how much notice is required and whether a makeup class is available for the specific plan.'),('Written confirmation','Makeup availability and deadlines must be stated in the agreed lesson terms, rather than assumed from this website.')]),
 'class-recording':('Class recordings',[('Ask before recording','A recording arrangement must be explained and approved before it is used. Confirm whether the session is recorded and what notice or permission is needed.'),('Access and retention','Student recordings belong in an approved restricted-access learning system. Confirm the authorised viewers, retention period and deletion process.'),('Safe sharing','Do not publish or forward a learner’s recording, screenshot or private report without appropriate authorisation. Public website examples must use authorised or anonymised material.')]),
 'safeguarding':('Safeguarding information',[('Before the first lesson','Ask about teacher screening, conduct expectations, parent communication and the approved teaching platform. FCC must designate an approved safeguarding lead and reporting channel before enrolling children.'),('During online learning','Use agreed official communication channels. Parents should understand joining arrangements and how concerns can be raised. Do not share private child data in open groups.'),('If you have a concern','For an immediate emergency, contact the emergency services where you are. For a service concern, use a confirmed official support channel and avoid including sensitive student detail in a public message.'),('Operational approval','This information is a parent preparation guide. A designated lead, escalation process, staff training and approved operating policy still require management verification.')]),
 'complaints':('Questions & complaints',[('Start with a clear reference','Use the contact form when active or an official listed contact channel. If you have an enquiry reference, include it so the team can locate your request.'),('Share only what is necessary','Describe the lesson or service issue and the outcome you would like to discuss. Do not upload identity documents or detailed child records through a public form.'),('Response and escalation','The operator must confirm complaint ownership, response targets, escalation and closure arrangements in its approved policy. No unconfirmed response deadline is promised here.')]),
 'accessibility':('Accessibility statement',[('The intended experience','The website provides labelled controls, visible keyboard focus, a skip link, a motion pause control, responsive layouts and reduced-motion support. Enquiry errors identify fields and retain entered values for retry.'),('Learning resources','Original publisher PDFs and videos vary in their tagging, reading order and captions. Some resources may need an alternative explanation or accessible format. Ask the teaching team about a suitable learning alternative.'),('Report a barrier','Use the contact form when available or an official listed contact channel. Describe the page, device, browser and what prevented you from using it. Avoid sharing private student information.'),('Verification limits','The implementation has been checked with automated link, markup and workflow tests and browser review. It is not a claim of independent WCAG certification or testing on every assistive technology.')])
}

def policy_page(slug):
    title,sections=POLICY_CONTENT[slug]
    approved=CONFIG.get('policies',{}).get(slug,{})
    if approved.get('approved') is True and approved.get('sections'):
        sections=[(x['heading'],x['text']) for x in approved['sections']]
    state='Approved operator information' if approved.get('approved') is True else 'Current website information & parent guidance'
    return title, '<section class="shell section audit-policy"><span class="eyebrow">'+state.upper()+'</span><h1>'+e(title)+'</h1><p class="audit-small">Updated 16 December 2026</p><div class="audit-policy-layout"><article>'+''.join('<section><h2>'+e(h)+'</h2><p>'+e(t)+'</p></section>' for h,t in sections)+'</article><aside><h2>Related information</h2>'+''.join('<a href="/'+k+'/">'+e(v[0])+'</a>' for k,v in POLICY_CONTENT.items() if k!=slug)+link('Contact & support','/contact/')+'</aside></div></section>'

def cookie_preferences():
    return '''<dialog class="audit-privacy-dialog" data-privacy-dialog aria-labelledby="privacy-choice-title"><form method="dialog"><button class="audit-dialog-close" aria-label="Close privacy preferences">Close</button></form><h2 id="privacy-choice-title">Your privacy preferences.</h2><p>Necessary browser settings keep the website usable. Optional measurement is off unless it is approved and you choose to allow it. Your enquiry details are never used as analytics fields.</p><div class="hero-actions"><button type="button" class="btn secondary" data-consent-choice="refused">Necessary only</button><button type="button" class="btn primary" data-consent-choice="allowed">Allow optional measurement</button></div><p class="audit-small" data-consent-status role="status" aria-live="polite"></p><a href="/cookies/">Read cookies & preferences</a></dialog>'''

def extra_pages(page):
    page('/academics/','Academic Education','Explore managed one-to-one academic tutoring by subject, learning stage and curriculum.', '<section class="shell section audit-page-intro"><span class="eyebrow">ACADEMIC EDUCATION</span><h1>A plan around<br>the learner.</h1><p>Bring the school course, a recent question and the goal you want to work towards. Discuss subject fit, teacher matching and a practical lesson plan.</p>'+link('Book a Free Demo','/book-a-demo/?programme=academics',True)+link('Explore all subjects','/subjects/')+'</section>'+academic_catalog()+process_section())
    page('/learning-hub/','Learning hub for families','Understand learning plans, parent updates and secure learning access.',learning_hub())
    for slug in ('hifz','quran-tafsir'):
        title,audience,_=COURSES[slug]
        page('/'+slug+'/',title+' enquiries',audience,'<section class="shell section audit-page-intro"><span class="eyebrow">AL-HUDA QURAN ACADEMY</span><h1>'+e(title)+'</h1><p>'+e(audience)+' Confirm teacher capacity, suitability and fees with admissions.</p></section>'+course_brief(slug))
    for slug in POLICY_CONTENT:
        if slug in ('privacy','cookies','terms','refund-cancellation','safeguarding'):continue
        title,body=policy_page(slug)
        page('/'+slug+'/',title,title+' information for Future Cloud Campus.',body)

COUNTRY_CONTEXT={
 'uk':('Europe/London','Bring the key stage, GCSE or A Level course and the exact exam board. Exam specifications can differ even within the same subject.'),
 'usa':('America/New_York','Share the state, school grade and current course. For AP or other exam preparation, bring the exact course and assessment goals.'),
 'canada':('America/Toronto','Share the province, school grade and local course title. Provincial curricula and graduation pathways differ.'),
 'uae':('Asia/Dubai','Share whether the school follows British, American, IB or another curriculum. Include the current unit and exam board where relevant.'),
 'saudi-arabia':('Asia/Riyadh','Share the school’s curriculum and teaching language. Confirm the learner’s current topics and any school-specific assessment requirements.'),
 'qatar':('Asia/Qatar','Bring the school curriculum, year group and upcoming assessment dates. Discuss language needs and a timetable in Qatar local time.'),
 'oman':('Asia/Muscat','Share the school year, curriculum and exam board. Confirm local lesson times and the family’s preferred days before agreeing a schedule.'),
 'other-countries':('UTC','Tell admissions the country, nearest city or IANA time zone, curriculum and school year. A local time avoids confusion when daylight saving changes.')
}

def country_guidance(key):
    zone,copy=COUNTRY_CONTEXT[key]
    return '<section class="shell section audit-local-guide">'+intro('LOCAL PLANNING','Your school context matters.',copy)+'<div class="audit-facts"><span>Time-zone example: '+e(zone)+'</span><span>Local time: <time data-local-clock="'+zone+'">Check your local clock</time></span></div><p>Large countries have several time zones. Confirm the family’s exact time zone and lesson availability; this guide is not a promise of local offices or teacher availability.</p>'+link('Discuss your timetable','/book-a-demo/?'+urlencode({'country':key}),True)+'</section>'

def enhance_body(path,body):
    from page_scenes import render_scene
    key=path.strip('/')
    if key=='contact':
        from enhancements import social_section
        return enquiry_form('contact')+social_section()
    if key in COURSES and key not in ('hifz','quran-tafsir'):
        marker=body.find('</section>')+len('</section>')
        body=body[:marker]+course_brief(key)+body[marker:]
    if key=='quran-education':
        body=body.replace('DEDICATED LEARNING PATH','AL-HUDA QURAN ACADEMY').replace('<h1>Quran Education</h1>','<h1>Quran learning.<br>With care and purpose.</h1>')
        extra='<section class="shell section audit-quran-paths">'+intro('DISCUSS YOUR NEXT LEVEL','Memorisation and deeper understanding.','Ask about teacher capacity, starting requirements and a suitable approach before enrolling.')+'<div class="audit-programme-grid">'+''.join('<article class="audit-mini-card"><h3>'+e(COURSES[s][0])+'</h3><p>'+e(COURSES[s][1])+'</p>'+link('Explore this pathway','/'+s+'/')+'</article>' for s in ('hifz','quran-tafsir'))+'</div></section>'
        marker=body.find('</section>')+len('</section>')
        body=body[:marker]+extra+body[marker:]
    if key=='how-it-works':
        marker=body.find('</section>')+len('</section>')
        # Replace the earlier timeline so the journey is explained only once.
        timeline_end=body.find('</section>',marker)+len('</section>')
        body=body[:marker]+process_section()+body[timeline_end:]
    if key in COUNTRY_CONTEXT:
        body+=country_guidance(key)
    if key in ('parents','progress'):
        body+='<section class="shell section audit-callout">'+intro('FAMILY LEARNING HUB','Keep the next step clear.','Discuss learning objectives, parent updates and secure access to individual learning records.')+link('Learning hub for families','/learning-hub/',True)+'</section>'
    if key=='reviews':
        body=body.replace('Words from our families.','Parent feedback & learning conversations.').replace('Family feedback','Parent feedback')
    if key in ('academics','learning-hub','hifz','quran-tafsir','tutors') and 'data-page-scene' not in body:
        marker=body.find('</section>')
        if marker>=0:
            body=body[:marker]+render_scene(path)+body[marker:]
            body=body.replace('section audit-page-intro','section audit-page-intro audit-illustrated',1)
    return body


def academic_catalog():
    stages=[('Primary foundations','Reading, number sense and confident learning habits.'),('Middle school connections','Build methods, vocabulary and subject understanding.'),('Secondary preparation','Discuss school topics, assessment and exam-board requirements.'),('Higher secondary focus','Explore subject depth, structured practice and the next academic goal.')]
    return '<section class="shell section">'+intro('ACADEMIC PATHWAYS','Support at the right stage.','Choose your school stage and bring the curriculum you follow. Subject fit, availability and lesson arrangements are agreed in the matching conversation.')+'<div class="audit-subject-match-grid">'+''.join('<article class="audit-mini-card"><h2>'+e(t)+'</h2><p>'+e(d)+'</p>'+link('Explore learning levels','/learning-levels/')+'</article>' for t,d in stages)+'</div><div class="hero-actions">'+link('Compare curricula','/curricula/',True)+link('Explore subjects','/subjects/')+link('Academic fees','/pricing/#academics-pricing')+'</div></section>'

