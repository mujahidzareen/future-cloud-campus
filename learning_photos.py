"""Local editorial photography for open columns in the FCC layouts."""

SUBJECTS = {
    'mathematics':'geometry', 'biology':'microscope', 'chemistry':'chemistry',
    'physics':'stars', 'science':'laboratory', 'english':'reading',
    'business-economics':'analysis', 'computer-it':'programming',
    'humanities':'globe', 'logical-reasoning':'logic', 'languages':'words',
}
COUNTRIES = {
    'uk':'online-class', 'usa':'remote-learning', 'canada':'revision',
    'oman':'study-desk', 'qatar':'home-lesson', 'uae':'laptop',
    'saudi-arabia':'lesson-plan', 'other-countries':'globe',
}
READING = {
    'averages':'charts', 'balancing-equations':'chemistry', 'costs-and-profit':'analysis',
    'diffusion':'laboratory', 'explain-a-quotation':'reading', 'forces-and-motion':'geometry',
    'fractions':'geometry', 'historical-evidence':'schoolbooks', 'opportunity-cost':'charts',
    'percentages':'analysis', 'trace-an-algorithm':'programming', 'water-cycle':'leaf',
    'choose-your-syllabus':'study-desk', 'exam-error-log':'notes',
    'first-online-lesson':'home-lesson', 'plan-a-study-week':'lesson-plan',
    'recall-check-retry':'revision',
}
QURAN = {
    'quran-reading':'quran-stand', 'quran-translation':'quran-window',
    'islamic-studies':'study-desk', 'noorani-qaida':'quran-window',
    'tajweed':'quran-stand', 'hifz':'quran-window', 'quran-tafsir':'quran-stand',
}

def picture(name, variant=''):
    # Decorative images only. No stock models are presented as staff or reviewers.
    return (f'<figure class="learning-photo {variant}" data-learning-photo aria-hidden="true">'
            f'<img loading="lazy" decoding="async" src="/assets/learning/{name}.webp" alt=""></figure>')

def framed(body, marker, name, variant='', end='</section>'):
    """Pair an existing copy block with its photo, keeping actions with the copy."""
    start = body.find(marker)
    if start < 0:
        return body
    start += len(marker)
    stop = body.index(end, start)
    block = ('<div class="lesson-pair '+variant+'"><div class="lesson-pair-copy">'+
             body[start:stop]+'</div>'+picture(name)+'</div>')
    return body[:start]+block+body[stop:]

def decorate(path, body):
    route = path.strip('/')
    def section(cls):
        return '<section class="shell section '+cls+'">'
    def beside_heading(marker, photo, mode=''):
        return framed(body, marker, photo, 'lesson-heading '+mode, '<div class="info-grid')
    if route in ('','about'):
        body = framed(body, section('audit-teacher-teaser'), 'teacher' if not route else 'teaching-maths','lesson-feature')
    if not route:
        body = framed(body, section('audit-pricing-preview'), 'family-study','lesson-reverse')
    if route in ('','academics','tutors','how-it-works'):
        name = {'':'online-class','academics':'study-group','tutors':'video-call','how-it-works':'home-lesson'}[route]
        body = framed(body, section('audit-process'), name, 'lesson-heading', '<ol class="audit-roadmap">')
    if route in ('contact','book-a-demo'):
        tag='</div><div class="audit-form-panel">'
        body = body.replace(tag,picture('video-call' if route=='contact' else 'remote-learning','lesson-enquiry')+tag,1)
    if route in ('parents','progress'):
        body=framed(body,section('audit-callout'),'family-computer' if route=='parents' else 'feedback')
    if route in COUNTRIES:
        body=framed(body,section('audit-local-guide'),COUNTRIES[route])
    if route in SUBJECTS:
        body=beside_heading('<section class="shell section">',SUBJECTS[route],'lesson-subject')
    if route in QURAN:
        body=framed(body,section('audit-course-brief'),QURAN[route],'lesson-heading','<div class="audit-course-grid">')
    if route=='pricing':
        body=framed(body,section('audit-pricing'),'planning','lesson-heading','<div class="audit-programme-grid">')
    if route=='quran-education':
        body=framed(body,section('learning-hub'),'quran-window')
        tag='</a></div></section>'
        start=body.index('<div class="subject-grid quran-grid">')
        body=body[:start]+body[start:].replace(tag,'</a>'+picture('quran-stand','lesson-grid-photo')+'</div></section>',1)
    if route=='learning-hub':
        body=body.replace('</article></div><aside class="audit-callout">','</article>'+picture('family-computer','lesson-grid-photo')+'</div><aside class="audit-callout">',1)
    if route.startswith(('journal/','free-notes/')) and route.split('/')[-1] in READING:
        body=body.replace('</aside>',picture(READING[route.split('/')[-1]],'lesson-aside')+'</aside>',1)
    if route=='faq':
        tag='</div><div class="accordion">'
        body=body.replace(tag,picture('laptop','lesson-faq')+tag,1)
    if route=='learning-levels':
        tag='</div><div class="pathway-picker-panel">'
        body=body.replace(tag,picture('schoolbooks','lesson-faq')+tag,1)
    if route=='try-a-lesson':
        body=body.replace('</aside>',picture('geometry','lesson-aside')+'</aside>',1)
    if route=='custom-package':
        body=body.replace('</aside>',picture('lesson-plan','lesson-aside')+'</aside>',1)
    if route.startswith('curricula/'):
        name={'british':'notes','american':'alphabet','ib':'study-partners','pakistan':'revision'}.get(route.split('/')[-1])
        if name:body=framed(body,section('pathway-callout'),name,'lesson-path')
    return body
