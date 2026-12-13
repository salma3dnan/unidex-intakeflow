from datetime import date, datetime
from .time_metrics import elapsed_stage_days

STAGE_STALE_DAYS = 14  # proposed operating threshold, not customer validated
INTAKE_WINDOW_DAYS = 30


def evaluate_case(case, today:date, now:datetime):
    """A deterministic list of traceable exceptions; no predictive scoring."""
    alerts=[]
    for task in case.tasks:
        if task.completed_at is None and task.due_date < today:
            alerts.append({'code':'OVERDUE_FOLLOWUP','severity':'urgent', 'title':'Follow-up is overdue',
              'explanation':f'“{task.title}” was due {task.due_date.isoformat()}.',
              'evidence':{'type':'followup_task','id':task.id,'due_date':task.due_date.isoformat(),'task_title':task.title},
              'action':'Complete the follow-up or agree a new due date.', 'missing_data':[]})
    for doc in case.documents:
        if doc.status=='correction':
            alerts.append({'code':'DOCUMENT_CORRECTION','severity':'urgent', 'title':'Document needs correction',
              'explanation':f'{doc.label} requires correction; reason: {doc.correction_reason or "not recorded"}.',
              'evidence':{'type':'document_requirement','id':doc.id,'status':doc.status,'correction_reason':doc.correction_reason,'document_label':doc.label},
              'action':'Request a corrected version and update its verification status.',
              'missing_data':[] if doc.correction_reason else ['correction_reason']})
    if case.intake_date is None:
        alerts.append({'code':'UNKNOWN_INTAKE','severity':'info','title':'Intended intake is unknown',
          'explanation':'No target intake date has been recorded. Intake risk cannot be evaluated.',
          'evidence':{'type':'case','id':case.id,'intake_date':None},
          'action':'Confirm the intended intake date.', 'missing_data':['intake_date']})
    else:
        days=(case.intake_date-today).days
        if 0<=days<=INTAKE_WINDOW_DAYS:
            pending=[d.label for d in case.documents if d.status != 'verified']
            if pending:
                alerts.append({'code':'INTAKE_DEPENDENCY','severity':'urgent' if days<=14 else 'watch',
                  'title':'Intake approaching with open requirements',
                  'explanation':f'{days} days until intended intake; {len(pending)} requirement(s) not verified: '+', '.join(pending)+'.',
                  'evidence':{'type':'case','id':case.id,'intake_date':case.intake_date.isoformat(),'unverified_documents':pending,'days_to_intake':days},
                  'action':'Review unresolved requirements and confirm realistic options with relevant parties.',
                  'missing_data':[], 'caveat':'This is not a visa, admission, or arrival prediction.'})
        elif days<0 and case.stage.name!='Completed':
            alerts.append({'code':'PAST_INTAKE','severity':'urgent','title':'Target intake date has passed',
              'explanation':f'Intended intake date was {case.intake_date.isoformat()}; no revised date recorded.',
              'evidence':{'type':'case','id':case.id,'intake_date':case.intake_date.isoformat()},
              'action':'Confirm whether the intended intake has changed.', 'missing_data':['revised_intake_confirmation']})
    age=elapsed_stage_days(case.stage_started_at, now)
    if age is None:
        alerts.append({'code':'UNKNOWN_STAGE_AGE','severity':'info','title':'Stage entry time needs review',
          'explanation':'Stage entry time is missing or in the future; elapsed age cannot be determined.',
          'evidence':{'type':'case','id':case.id},
          'action':'Verify the recorded stage transition timestamp.','missing_data':['valid_stage_started_at']})
    if age is not None and age>STAGE_STALE_DAYS and case.stage.name!='Completed':
        alerts.append({'code':'STAGE_AGE','severity':'watch','title':'Long time in current stage',
          'explanation':f'{age} elapsed days in “{case.stage.name}”; proposed review threshold is {STAGE_STALE_DAYS} days.',
          'evidence':{'type':'stage_transition','stage_started_at':case.stage_started_at.isoformat(),'stage':case.stage.name,'stage_age_days':age,'review_threshold_days':STAGE_STALE_DAYS},
          'action':'Review latest handoff context. This alone does not establish the cause of delay.',
          'missing_data':['confirmed_delay_reason']})
    return sorted(alerts, key=lambda a: {'urgent':0,'watch':1,'info':2}[a['severity']])
