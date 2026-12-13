/* IntakeFlow staff workspace localization. UI strings are separate from business rules.
   Arabic is the first-visit default; language preference is kept only in this browser. */
(function(global) {
  'use strict';
  const translations = {
    ar: {
      skip:'تجاوز إلى المحتوى الرئيسي',brandEyebrow:'مساحة هادئة لإدارة ما يستحق الاهتمام',
      hero:'من الاستفسار الأول إلى موعد الوصول.',heroLead:'ليست مجرد قائمة طلاب؛ بل صورة يومية لما يحتاج إلى متابعة، وما تغيّر، وما الخطوة التالية.',
      brandCaption:'مكتب متابعة الطلبات / نموذج أولي ٠١',privateWorkspace:'مساحة عمل داخلية للموظفين',syntheticDemo:'بيانات تجريبية',
      welcome:'أهلًا بك في مساحة العمل',loginLead:'سجّل الدخول لمراجعة طلبات اليوم. جميع الأسماء والجهات المعروضة افتراضية.',
      username:'اسم المستخدم',password:'كلمة المرور',passwordPlaceholder:'كلمة مرور النسخة التجريبية',login:'الدخول إلى مساحة العمل',
      localOnly:'نسخة محلية تجريبية · لا تحتوي على بيانات طلاب حقيقية',
      operations:'فريق UNidex · متابعة الطلبات',signout:'تسجيل الخروج',workspace:'مساحة العمل',
      briefingNav:'ملخص اليوم',casesNav:'طلبات الطلاب',analyticsNav:'سجل التحليلات',
      railQuote:'القرار للموظف. والمعلومات قابلة للمراجعة.',demoBuild:'نسخة للعرض والتجربة',closeDialog:'إغلاق تفاصيل الطلب',home:'العودة إلى ملخص اليوم',
      loading:'جارٍ تحميل البيانات…',loadFailure:'تعذر تحميل البيانات. تحقّق من الاتصال وحاول مجددًا.',
      dateUnknown:'لم يُحدَّد',unknown:'غير معروف',notAssigned:'غير مُسنَد',partnerNotRecorded:'الجهة التعليمية غير مسجلة',
      daySingular:'يوم',daysAgo:'انقضى الموعد منذ {days} يوم',daysRemaining:'متبقٍ {days} يوم',today:'اليوم',
      labelUrgent:'عاجل',labelWatch:'للمراجعة',labelInfo:'معلومة',labelClear:'لا توجد تنبيهات نشطة',
      titleBriefing:'أولويات <em>اليوم.</em>',kickerBriefing:'ملخص اليوم / {date}',introBriefing:'صورة أولية للقرارات اليومية. لكل تنبيه سبب واضح وأدلة وإجراء مقترح.',asideBriefing:'مساحة عملك في لمحة',
      casesToReview:'طلبات تحتاج إلى متابعة',overdueTasks:'متابعات متأخرة',casesInView:'طلبات ظاهرة',
      priorityKicker:'٠١ / الأولويات',priorityTitle:'الأولوية الآن',flaggedCases:'{count} طلبات عليها تنبيهات',
      openCase:'فتح الطلب {code} للطالب {name}',next:'الإجراء التالي:',browse:'عرض جميع الطلبات',
      noExceptions:'لا توجد تنبيهات وفق قواعد النسخة التجريبية الحالية.',
      horizonKicker:'٠٢ / المواعيد المقبلة',horizonTitle:'مواعيد الالتحاق',daysOut:'يوم للموعد',unverifiedCount:'{count} مستندات لم تُتحقق بعد',
      assumptionsTitle:'ما الذي لا نفترضه؟',assumptionsText:'اقتراب موعد الالتحاق لا يعني قبولًا أو نتيجة محددة للتأشيرة. المعلومات الناقصة تبقى غير مؤكدة.',
      progressKicker:'٠٣ / تقدم اعتيادي',progressTitle:'طلبات تسير دون تنبيه',clearCount:'{count} طلبات دون تنبيه حسب القواعد الحالية',
      progressEmpty:'كل الطلبات تتضمن حاليًا سببًا للمراجعة؛ وهذا لا يعني بالضرورة وجود تأخير.',
      syntheticNotice:'بيانات للعرض فقط · الأسماء والتواريخ ومراحل الإجراءات افتراضية، ولم يقرّها العميل كإجراءات فعلية.',
      casebookKicker:'سجل الطلبات / جميع الطلبات المتاحة',casebookTitle:'لكل طلب <em>حكايته.</em>',casebookIntro:'ابحث عن طلب، وراجع مرحلته الحالية، ثم افتح سجل التغييرات والأسباب.',
      syntheticRecords:'{count} سجلات تجريبية',searchCases:'البحث في الطلبات',searchPlaceholder:'ابحث باسم الطالب أو رقم الطلب أو البرنامج…',filterStage:'تصفية حسب المرحلة',allStages:'جميع المراحل',
      case:'الطلب',currentStage:'المرحلة الحالية',intakeDate:'موعد الالتحاق المقصود',assignedTo:'مسؤول المتابعة',signal:'التنبيه',open:'فتح',review:'مراجعة',alerts:'{count} تنبيه',noAlerts:'لا توجد تنبيهات',showingCases:'عرض {count} طلبات',noMatchingCases:'لا توجد طلبات تطابق البحث أو التصفية.',
      ledgerKicker:'سجل التحليلات / تعريفات واضحة',ledgerTitle:'نقيس العمل، <em>لا التخمين.</em>',ledgerIntro:'تحليلات قابلة للتتبع؛ جميع النتائج مبنية على الطلبات أو المتابعات أو الأحداث المسجلة.',asOf:'حتى {date}',
      sampleObservation:'ملاحظات مستمدة من بيانات العرض',activeCases:'{count} طلبات نشطة',fictionalJourneys:'من أصل {count} طلبات تجريبية',overdueCount:'{count} متابعات متأخرة',metricContext:'تحتاج إلى مراجعة. لا تُحسب مدة المرحلة المكتملة إلا عندما يوجد انتقال مسجل.',
      evidenceAction:'من الأدلة إلى الإجراء',reviewOrder:'ترتيب المراجعة المقترح',reviewOrderNote:'اقتراحات قائمة على قواعد واضحة لمساعدة الموظف؛ وليست توقعات أو نتائج أعمال مؤكدة.',otherSignals:'{count} تنبيهات أخرى لهذا الطلب',noAlertsData:'لا توجد استثناءات في مجموعة البيانات الحالية.',
      distribution:'التوزيع',responsibility:'المسؤوليات',completedEvents:'الأحداث المكتملة',corrections:'التصحيحات',limitations:'حدود البيانات',requirements:'متطلبات المستندات',
      stageDistribution:'الطلبات حسب المرحلة',staffWorkload:'الطلبات المسندة لكل موظف',stageThroughput:'الانتقالات بين المراحل',stageThroughputNote:'يُحسب الخروج المسجل من المرحلة فقط، وليس عدد الطلبات المفتوحة.',
      stageDuration:'مدة المراحل المكتملة',exitedStage:'المرحلة السابقة',sample:'عدد المشاهدات',medianDays:'الوسيط (بالأيام)',noDurations:'لا توجد انتقالات مكتملة مسجلة لاحتساب المدة.',
      correctionReasons:'أسباب طلب التصحيح المتكررة',correctionNote:'يُحسب طلب التصحيح عند تسجيل حدث جديد؛ الحالات التجريبية الأولية لا تُحسب أحداثًا سابقة.',
      partnerDeferred:'مقارنة الجهات التعليمية مؤجلة',partnerCaveat:'العينة التجريبية غير كافية لمقارنة مدد الإجراءات بين الجهات بصورة موثوقة. لا ننسب أسباب التأخير إلى أي جهة دون دليل.',
      docsByType:'حالات المستندات حسب النوع',requirement:'المستند',missing:'ناقص',correction:'يحتاج تصحيحًا',received:'مستلم',verified:'تم التحقق',all:'الإجمالي',noRequirements:'لا توجد متطلبات مسجلة؛ لا يمكن استنتاج اكتمال البيانات.',
      docCountsNote:'الأعداد تمثل سجلات المتطلبات، لا عدد الطلاب. «مستلم» لا تعني «تم التحقق».',
      interpretation:'ملاحظة تفسيرية:',interpretationNote:'مدد المراحل هي أيام زمنية محسوبة من أحداث الانتقال، وليست دليلًا على أسباب التأخير. لا توجد نتائج عملاء أو تصنيفات جهات أو توقعات مثبتة.',
      exportNotice:'التصدير يضم أرقام الطلبات وبيانات الأحداث فقط، دون أسماء الطلاب أو محتويات المستندات.',exportEvents:'تصدير سجل الأحداث CSV',
      storyKicker:'تفاصيل الطلب / سجل قابل للمراجعة',currentStageValue:'المرحلة الحالية: {stage}',stageTimingUnknown:'وقت بداية المرحلة غير مؤكد',stageAge:'{days} يومًا مكتملًا في هذه المرحلة',
      intendedIntake:'موعد الالتحاق المقصود',caseOwner:'مسؤول الطلب',explainKicker:'٠١ / أسباب المتابعة',whyFlagged:'لماذا يحتاج الطلب إلى متابعة؟',suggestedAction:'الإجراء المقترح:',missingData:'معلومات ناقصة أو غير مؤكدة:',noActiveExceptions:'لا توجد تنبيهات نشطة وفق قواعد النسخة التجريبية.',
      documentsKicker:'٠٢ / متابعة المستندات',documentRequirements:'المستندات المطلوبة',statusMetadata:'هذه حالات مسجلة فقط؛ لا تُرفع ملفات أصلية ولا تُخزن في هذا النموذج.',recorded:'الحالة المسجلة:',statusFor:'حالة {document}',correctionReason:'سبب التصحيح',chooseReason:'اختر سبب التصحيح',saveStatus:'حفظ الحالة',
      tasksKicker:'٠٣ / أعمال المتابعة',assignedFollowups:'المتابعات المسندة',due:'الموعد:',completed:'مكتملة',openStatus:'مفتوحة',reopen:'إعادة فتح',markComplete:'تحديد كمكتملة',noTasks:'لا توجد متابعات مسجلة لهذا الطلب.',
      stageKicker:'٠٤ / نقل الطلب',moveStage:'تغيير مرحلة الطلب',adjacentStage:'المرحلة التالية أو السابقة المسموح بها',chooseStage:'اختر مرحلة',reasonRequired:'سبب التغيير (يُحفظ في السجل)',stageReasonPlaceholder:'مثلًا: أكدت المؤسسة استلام الطلب',saveStage:'تسجيل تغيير المرحلة',noAdjacentStages:'لا توجد مرحلة مجاورة متاحة.',
      historyKicker:'٠٥ / السجل الزمني',caseStory:'سجل مراحل الطلب',historyIntro:'الأحدث أولًا. يوضح كل حدث الإجراء والوقت والموظف المسؤول.',eventReason:'السبب:',noHistory:'لم تُسجّل أحداث لهذا الطلب بعد.',
      caseNotice:'تُسجَّل التغييرات كأحداث متتابعة. هذا النموذج لا يحل محل إجراءات عميل معتمدة أو تدقيق إنتاجي رسمي.',
      signedIn:'تم تسجيل الدخول',signedOut:'تم تسجيل الخروج',openedCase:'تم فتح الطلب {code}',saved:'حُفظ التغيير، وتحدّث سجل الطلب وملخص اليوم.',noChange:'لا توجد تغييرات جديدة للحفظ.',failedAction:'تعذر تنفيذ الإجراء:',signoutFailed:'تعذر تسجيل الخروج، حاول مرة أخرى.',
      serverError:'تعذر إتمام الطلب. حاول مرة أخرى.',networkError:'تعذر الاتصال بالخادم. تحقق من تشغيل النظام ثم أعد المحاولة.',badCredentials:'اسم المستخدم أو كلمة المرور غير صحيحة.',signInRequired:'يرجى تسجيل الدخول.',sessionExpired:'انتهت الجلسة أو أصبحت غير صالحة. سجّل الدخول مجددًا.',forbidden:'ليست لديك صلاحية لتنفيذ هذا الإجراء.',csrf:'تعذر التحقق من أمان الطلب. حدّث الصفحة وسجّل الدخول.',notFound:'لم يُعثر على السجل المطلوب.',wrongStage:'لا يمكن تجاوز المراحل؛ اختر المرحلة السابقة أو التالية.',alreadyInStage:'الطلب موجود بالفعل في هذه المرحلة.',invalidReason:'اكتب سببًا واضحًا من خمسة أحرف على الأقل.',invalidCorrection:'عند اختيار «يحتاج تصحيحًا»، يجب تحديد سبب التصحيح.',invalidDocumentStatus:'حالة المستند غير صحيحة.',unrecognizedError:'يرجى مراجعة المدخلات والمحاولة مجددًا.',fieldError:'راجع هذا الحقل.',
      eventCaseCreated:'فُتح طلب تجريبي',eventStageEntered:'بدأت مرحلة {stage}',eventDocumentRecorded:'سُجل المستند «{document}» بحالة «{status}»',eventDocChanged:'تغيرت حالة «{document}» من «{old}» إلى «{next}»',eventStageChanged:'انتقل الطلب من «{old}» إلى «{next}»',eventTaskDone:'اكتملت المتابعة: {task}',eventTaskReopened:'أُعيد فتح المتابعة: {task}',eventUnknown:'حدث مسجل: {message}',
      missingKeyIntake:'موعد الالتحاق',missingKeyStage:'تاريخ بدء المرحلة',missingKeyDelay:'سبب التأخير المؤكد',missingKeyRevision:'تأكيد تعديل موعد الالتحاق',missingKeyCorrection:'سبب التصحيح',
      ruleOverdueTitle:'متابعة متأخرة',ruleOverdueExplain:'كانت المتابعة «{task}» مستحقة في {date}.',ruleOverdueAction:'أكمل المتابعة أو اتفق على موعد جديد.',
      ruleCorrectionTitle:'مستند يحتاج إلى تصحيح',ruleCorrectionExplain:'المستند «{document}» يحتاج إلى تصحيح. السبب: {reason}.',ruleCorrectionAction:'اطلب نسخة مصححة، ثم حدّث حالة التحقق.',
      ruleUnknownIntakeTitle:'موعد الالتحاق غير محدد',ruleUnknownIntakeExplain:'لم يُسجل موعد الالتحاق المقصود، لذلك لا يمكن تقييم قربه.',ruleUnknownIntakeAction:'تأكد من موعد الالتحاق المقصود.',
      ruleIntakeTitle:'اقتراب موعد الالتحاق مع متطلبات غير مكتملة',ruleIntakeExplain:'متبقٍ {days} يومًا على موعد الالتحاق، وهناك {count} متطلبات لم يُتحقق منها: {documents}.',ruleIntakeAction:'راجع المتطلبات العالقة وتأكد من الخيارات الواقعية مع الجهات المعنية.',
      rulePastTitle:'تجاوز موعد الالتحاق المستهدف',rulePastExplain:'كان موعد الالتحاق المقصود {date}، ولم يُسجل موعد بديل.',rulePastAction:'تأكد مما إذا كان موعد الالتحاق قد تغير.',
      ruleUnknownStageTitle:'تاريخ بداية المرحلة بحاجة إلى مراجعة',ruleUnknownStageExplain:'تاريخ بداية المرحلة مفقود أو غير صحيح؛ لا يمكن احتساب المدة.',ruleUnknownStageAction:'راجع التوقيت المسجل للانتقال إلى المرحلة.',
      ruleStageAgeTitle:'مدة طويلة في المرحلة الحالية',ruleStageAgeExplain:'مضى {days} يومًا مكتملًا في مرحلة «{stage}». حد المراجعة المقترح {threshold} يومًا.',ruleStageAgeAction:'راجع تفاصيل التسليم الأخير؛ طول المدة وحده لا يثبت سبب التأخير.',
      reasonUnreadable:'نسخة غير واضحة',reasonExpired:'مستند منتهي الصلاحية',reasonMissingPage:'صفحة ناقصة',reasonMismatch:'بيانات غير متطابقة',reasonOther:'سبب آخر',reasonNotRecorded:'لم يُسجل السبب'
    },
    en: {
      skip:'Skip to main content',brandEyebrow:'A quieter way to manage what matters',hero:'The work between <em>enquiry</em> and departure.',heroLead:'Not another database of students. A daily picture of what needs attention, what changed, and what comes next.',brandCaption:'THE DEPARTURE DESK / PILOT CONCEPT 01',
      privateWorkspace:'PRIVATE STAFF WORKSPACE',syntheticDemo:'SYNTHETIC DEMO',welcome:'Welcome to your desk.',loginLead:"Sign in to review today’s cases. All student and institution names are fictional.",username:'Username',password:'Password',passwordPlaceholder:'Demo password',login:'Enter the desk',localOnly:'Local prototype only · No real student information',operations:'Student intake operations / Decision intelligence',signout:'Sign out',workspace:'WORKSPACE',briefingNav:"Today's briefing",casesNav:'Student applications',analyticsNav:'Evidence ledger',railQuote:'Human decisions. Traceable evidence.',demoBuild:'DEMONSTRATION BUILD',closeDialog:'Close case details',home:'IntakeFlow home',loading:'Loading data…',loadFailure:'Could not load data. Check your connection and retry.',dateUnknown:'Not confirmed',unknown:'Unknown',notAssigned:'Unassigned',partnerNotRecorded:'Partner not recorded',daySingular:'day',daysAgo:'{days} days past',daysRemaining:'{days} days',today:'Today',labelUrgent:'Urgent',labelWatch:'Review',labelInfo:'Information',labelClear:'No active alerts',
      titleBriefing:'The work that <em>cannot wait.</em>',kickerBriefing:'THE DAILY NOTE / {date}',introBriefing:'A view of potential daily decisions. Each exception includes a reason, evidence and next possible action.',asideBriefing:'YOUR DESK, AT A GLANCE',casesToReview:'Cases requiring review',overdueTasks:'Overdue follow-ups',casesInView:'Cases in view',priorityKicker:'01 / EXCEPTIONS FIRST',priorityTitle:'Priority desk',flaggedCases:'{count} cases flagged',openCase:'Open case {code} for {name}',next:'Next:',browse:'Browse the casebook',noExceptions:'No current exceptions under the proposed demo rules.',horizonKicker:'02 / LOOKING AHEAD',horizonTitle:'Intake horizon',daysOut:'DAYS OUT',unverifiedCount:'{count} requirements unverified',assumptionsTitle:'What we do not assume',assumptionsText:'Approaching an intake date does not predict admission or visa success. Missing evidence remains explicitly unknown.',progressKicker:'03 / NORMAL PROGRESS',progressTitle:'Moving without an exception',clearCount:'{count} cases clear under current rules',progressEmpty:'Every case currently has a review signal. This does not mean every case is delayed.',syntheticNotice:'DEMONSTRATION DATA · Names, dates and workflow stages are synthetic product hypotheses, not validated client records.',
      casebookKicker:'THE CASEBOOK / ALL WORK IN VIEW',casebookTitle:'Every journey has <em>a story.</em>',casebookIntro:'Find a case, review its last known stage, and open its full decision history.',syntheticRecords:'{count} SYNTHETIC RECORDS',searchCases:'Search cases',searchPlaceholder:'Search name, case code or program…',filterStage:'Filter by stage',allStages:'All stages',case:'Case',currentStage:'Current stage',intakeDate:'Intended intake',assignedTo:'Assigned to',signal:'Signal',open:'Open',review:'Review',alerts:'{count} alerts',noAlerts:'No alerts',showingCases:'Showing {count} cases',noMatchingCases:'No cases match your search or filter.',
      ledgerKicker:'EVIDENCE LEDGER / DEFINITIONS MATTER',ledgerTitle:'Measure the work. <em>Not assumptions.</em>',ledgerIntro:'A small, traceable analytical layer. Values come from cases, tasks or historical events.',asOf:'AS OF {date}',sampleObservation:'Observed from the current demo dataset',activeCases:'{count} active cases',fictionalJourneys:'across {count} fictional journeys',overdueCount:'{count} overdue follow-ups',metricContext:'require review. Stage durations appear only after recorded transitions.',evidenceAction:'FROM EVIDENCE TO ACTION',reviewOrder:'Suggested review order',reviewOrderNote:'Rule-based suggestions for staff judgment, not predictive scores or confirmed outcomes.',otherSignals:'{count} other signals on this case',noAlertsData:'No exceptions in the current dataset.',distribution:'DISTRIBUTION',responsibility:'RESPONSIBILITY',completedEvents:'COMPLETED EVENTS',corrections:'CORRECTIONS',limitations:'LIMITATIONS',requirements:'REQUIREMENTS',stageDistribution:'Cases by workflow stage',staffWorkload:'Assigned workload',stageThroughput:'Stage throughput',stageThroughputNote:'Counts recorded exits only, not current cases.',stageDuration:'Observed stage duration',exitedStage:'Exited stage',sample:'Sample',medianDays:'Median days',noDurations:'Not available — no completed stage transitions recorded.',correctionReasons:'Recurring correction reasons',correctionNote:'Only recorded correction events are counted; initial statuses are not reconstructed.',partnerDeferred:'Partner comparisons deferred',partnerCaveat:'Synthetic samples cannot support reliable institution comparisons. Causes are not assigned without evidence.',docsByType:'Outstanding documents by type',requirement:'Requirement',missing:'Missing',correction:'Correction',received:'Received',verified:'Verified',all:'All',noRequirements:'No requirements recorded; completeness unknown.',docCountsNote:'Counts requirement records, not students. Received does not equal verified.',interpretation:'Interpretation note.',interpretationNote:'Stage durations are elapsed days from recorded transitions, not evidence of delay causes. No client outcomes or predictions are claimed.',exportNotice:'Export includes case codes and event facts, not student names or document contents.',exportEvents:'Export event ledger (.csv)',
      storyKicker:'CASE STORY / AUDITABLE HISTORY',currentStageValue:'Current stage: {stage}',stageTimingUnknown:'stage timing not confirmed',stageAge:'{days} elapsed days in stage',intendedIntake:'Intended intake',caseOwner:'Case owner',explainKicker:'01 / EXPLAINABLE ATTENTION',whyFlagged:'Why this case is flagged',suggestedAction:'Suggested next action:',missingData:'Unknown or missing:',noActiveExceptions:'No active exceptions under the current demo rules.',documentsKicker:'02 / REQUIREMENT TRACKING',documentRequirements:'Document requirements',statusMetadata:'Statuses are metadata only. Files are not uploaded or stored.',recorded:'Recorded:',statusFor:'Status for {document}',correctionReason:'Correction reason',chooseReason:'Select reason',saveStatus:'Save status',tasksKicker:'03 / FOLLOW-UP WORK',assignedFollowups:'Assigned follow-ups',due:'Due',completed:'Completed',openStatus:'Open',reopen:'Reopen',markComplete:'Mark complete',noTasks:'No follow-ups recorded for this case.',stageKicker:'04 / CONTROLLED HANDOFF',moveStage:'Move to another stage',adjacentStage:'Adjacent workflow stage',chooseStage:'Choose a stage',reasonRequired:'Reason for change (recorded in history)',stageReasonPlaceholder:'e.g. Institution acknowledged submission',saveStage:'Record stage change',noAdjacentStages:'No adjacent stages available.',historyKicker:'05 / CHRONOLOGICAL EVIDENCE',caseStory:'Case story',historyIntro:'Most recent activity first. Each entry records action, time and staff.',eventReason:'Reason:',noHistory:'No case events recorded yet.',caseNotice:'Changes are append-only case events in this prototype, not a validated client process or production audit.',signedIn:'Signed in',signedOut:'Signed out',openedCase:'Opened case {code}',saved:'Change saved. History and briefing refreshed.',noChange:'No change to save.',failedAction:'Action failed:',signoutFailed:'Sign out failed. Please retry.',serverError:'Could not complete request. Retry.',networkError:'Unable to connect to server. Check it is running.',badCredentials:'Incorrect username or password.',signInRequired:'Sign in required.',sessionExpired:'Session expired or invalid. Please sign in.',forbidden:'You do not have permission for this action.',csrf:'Session security check failed. Refresh and sign in.',notFound:'Record not found.',wrongStage:'Choose an adjacent stage; skipped stages are not permitted.',alreadyInStage:'Case is already in that stage.',invalidReason:'Enter a meaningful reason (at least 5 characters).',invalidCorrection:'Select a correction reason for a document that needs correction.',invalidDocumentStatus:'Invalid document status.',unrecognizedError:'Review your input and try again.',fieldError:'Check this field.',
      eventCaseCreated:'Demo case opened',eventStageEntered:'Entered {stage}',eventDocumentRecorded:'Recorded {document}: {status}',eventDocChanged:'Updated {document} from {old} to {next}',eventStageChanged:'Moved from {old} to {next}',eventTaskDone:'Completed follow-up: {task}',eventTaskReopened:'Reopened follow-up: {task}',eventUnknown:'Recorded event: {message}',missingKeyIntake:'Intake date',missingKeyStage:'Stage start date',missingKeyDelay:'Confirmed delay reason',missingKeyRevision:'Confirmation of revised intake',missingKeyCorrection:'Correction reason',
      ruleOverdueTitle:'Follow-up is overdue',ruleOverdueExplain:'“{task}” was due {date}.',ruleOverdueAction:'Complete follow-up or agree a new due date.',ruleCorrectionTitle:'Document needs correction',ruleCorrectionExplain:'{document} needs correction. Reason: {reason}.',ruleCorrectionAction:'Request a corrected version and update verification.',ruleUnknownIntakeTitle:'Intended intake is unknown',ruleUnknownIntakeExplain:'No intake date recorded; proximity cannot be assessed.',ruleUnknownIntakeAction:'Confirm the intended intake date.',ruleIntakeTitle:'Intake approaching with open requirements',ruleIntakeExplain:'{days} days to intake; {count} unverified requirements: {documents}.',ruleIntakeAction:'Review requirements and confirm viable options with relevant parties.',rulePastTitle:'Target intake date has passed',rulePastExplain:'Intended intake was {date}; no revised date recorded.',rulePastAction:'Check whether intended intake has changed.',ruleUnknownStageTitle:'Stage entry time needs review',ruleUnknownStageExplain:'Stage entry time missing or invalid; duration cannot be determined.',ruleUnknownStageAction:'Verify the recorded stage transition timestamp.',ruleStageAgeTitle:'Long time in current stage',ruleStageAgeExplain:'{days} elapsed days in {stage}; proposed review threshold is {threshold} days.',ruleStageAgeAction:'Review latest handoff context; time alone does not establish delay cause.',reasonUnreadable:'Unreadable',reasonExpired:'Expired',reasonMissingPage:'Missing page',reasonMismatch:'Mismatch',reasonOther:'Other',reasonNotRecorded:'Not recorded'
    }
  };
  const stages={
    'Inquiry':'استفسار أولي','Document collection':'جمع المستندات','Application submitted':'إرسال الطلب',
    'Application review':'مراجعة الطلب','Offer pending':'انتظار خطاب القبول','Visa preparation':'تجهيز التأشيرة',
    'Arrival preparation':'الاستعداد للوصول','Completed':'مكتمل'
  };
  const docs={'Academic transcript':'السجل الأكاديمي','Passport copy':'نسخة جواز السفر','Funding evidence':'إثبات القدرة المالية','Offer letter':'خطاب القبول','Programme preference':'التخصص المطلوب','Arrival checklist':'قائمة الاستعداد للوصول'};
  const programs={'Business Diploma':'دبلوم إدارة الأعمال','Computer Science':'علوم الحاسوب','English preparation':'التحضير للغة الإنجليزية','Engineering Diploma':'دبلوم الهندسة','General enquiry':'استفسار عام','Digital Marketing':'التسويق الرقمي'};
  const tasks={'Request corrected transcript':'طلب نسخة مصححة من السجل الأكاديمي','Confirm institutional decision':'الاستفسار عن قرار المؤسسة','Review received passport':'مراجعة نسخة جواز السفر المستلمة','Clarify funding document checklist':'توضيح مستندات الإثبات المالي المطلوبة','Ask intended intake month':'الاستفسار عن شهر الالتحاق المقصود','Follow up on submission':'متابعة الطلب المرسل','Confirm airport pickup arrangements':'تأكيد ترتيبات الاستقبال من المطار'};
  const missing={'intake_date':'missingKeyIntake','valid_stage_started_at':'missingKeyStage','confirmed_delay_reason':'missingKeyDelay','revised_intake_confirmation':'missingKeyRevision','correction_reason':'missingKeyCorrection'};
  const reasons={'unreadable':'reasonUnreadable','expired':'reasonExpired','missing_page':'reasonMissingPage','mismatch':'reasonMismatch','other':'reasonOther'};
  let locale='ar';
  try {if(global.localStorage?.getItem('intakeflow.locale')==='en')locale='en'}catch{}
  const t=(key,values={})=>{
    const template=translations[locale][key];
    if(template===undefined){return key}
    return template.replace(/\{([\w]+)\}/g,(_,k)=>String(values[k]??''));
  };
  const localize=(map,raw)=>locale==='ar'?(map[raw]??raw):(raw??'');
  const number=n=>n===null||n===undefined?'—':new Intl.NumberFormat(locale==='ar'?'ar-EG':'en-GB',{useGrouping:false}).format(n);
  const date=value=>{
    if(!value)return t('dateUnknown');
    const dt=new Date(String(value).slice(0,10)+'T12:00:00Z');
    if(Number.isNaN(dt.getTime()))return t('dateUnknown');
    const s=new Intl.DateTimeFormat(locale==='ar'?'ar-EG-u-ca-gregory':'en-GB',{timeZone:'UTC',day:'numeric',month:'long',year:'numeric'}).format(dt);
    return locale==='ar'?s+' م':s;
  };
  const time=value=>{
    const dt=new Date(value);
    if(Number.isNaN(dt.getTime()))return t('dateUnknown');
    return new Intl.DateTimeFormat(locale==='ar'?'ar-EG-u-ca-gregory':'en-GB',{dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Kuala_Lumpur'}).format(dt)+(locale==='ar'?' (بتوقيت ماليزيا)':' MYT');
  };
  const status=s=>t(({missing:'missing',received:'received',correction:'correction',verified:'verified'})[s]||'unknown');
  const reason=s=>s?t(reasons[s]||'reasonOther'):t('reasonNotRecorded');
  const stage=s=>localize(stages,s);
  const documentName=s=>localize(docs,s);
  const program=s=>localize(programs,s);
  const task=s=>localize(tasks,s);
  const owner=s=>s?localize({'Unassigned':'غير مُسنَد'},s):t('notAssigned');
  const missingValue=s=>t(missing[s]||'unknown');
  const labelSeverity=s=>t(({urgent:'labelUrgent',watch:'labelWatch',info:'labelInfo',clear:'labelClear'})[s]||'labelInfo');
  function rule(alert,c={}){
    const e=alert.evidence||{};
    const dateValue=e.due_date||e.intake_date;
    const docList=e.unverified_documents||[];
    const map={
      OVERDUE_FOLLOWUP:['ruleOverdueTitle','ruleOverdueExplain','ruleOverdueAction',()=>({task:task(e.task_title || c.tasks?.find(x=>x.id===e.id)?.title || t('unknown')),date:date(dateValue)})],
      DOCUMENT_CORRECTION:['ruleCorrectionTitle','ruleCorrectionExplain','ruleCorrectionAction',()=>({document:documentName(e.document_label||c.documents?.find(x=>x.id===e.id)?.label||t('unknown')),reason:reason(e.correction_reason)})],
      UNKNOWN_INTAKE:['ruleUnknownIntakeTitle','ruleUnknownIntakeExplain','ruleUnknownIntakeAction',()=>({})],
      INTAKE_DEPENDENCY:['ruleIntakeTitle','ruleIntakeExplain','ruleIntakeAction',()=>({days:number(e.days_to_intake??c.days_to_intake),count:number(docList.length),documents:docList.map(documentName).join('، ')})],
      PAST_INTAKE:['rulePastTitle','rulePastExplain','rulePastAction',()=>({date:date(dateValue)})],
      UNKNOWN_STAGE_AGE:['ruleUnknownStageTitle','ruleUnknownStageExplain','ruleUnknownStageAction',()=>({})],
      STAGE_AGE:['ruleStageAgeTitle','ruleStageAgeExplain','ruleStageAgeAction',()=>({days:number(e.stage_age_days??c.stage_age_days),stage:stage(e.stage||c.stage),threshold:number(e.review_threshold_days??14)})]
    };
    const row=map[alert.code||alert.rule];
    if(!row)return {title:alert.title,explanation:alert.explanation,action:alert.action,unknown:alert.missing_data||[]};
    const vars=row[3]();
    return {title:t(row[0]),explanation:t(row[1],vars),action:t(row[2]),unknown:(alert.missing_data||[]).map(missingValue)};
  }
  function eventText(event,c={}){
    const e=event.evidence||{};
    switch(event.type){
      case 'case_created':return t('eventCaseCreated');
      case 'stage_entered':return t('eventStageEntered',{stage:stage(e.to_stage||e.stage||'')});
      case 'document_recorded':return t('eventDocumentRecorded',{document:documentName(e.document),status:status(e.new_status)});
      case 'document_status_changed':return t('eventDocChanged',{document:documentName(e.document),old:status(e.old_status),next:status(e.new_status)});
      case 'stage_changed':return t('eventStageChanged',{old:stage(e.from_stage),next:stage(e.to_stage)});
      case 'task_status_changed':return t(e.completed?'eventTaskDone':'eventTaskReopened',{task:task(c.tasks?.find(x=>x.id===e.task_id)?.title||event.message.split(': ').slice(1).join(': ')||t('unknown'))});
      case 'task_completed':return t('eventTaskDone',{task:task(event.message.replace(/^Completed: /,''))});
      default:return t('eventUnknown',{message:event.message});
    }
  }
  function error(message,status){
    if(status===401)return message==='Incorrect credentials'?t('badCredentials'):t('sessionExpired');
    if(status===403)return /CSRF|origin|Cross-origin/.test(message)?t('csrf'):t('forbidden');
    if(status===404)return t('notFound');
    if(/correction reason|allowed correction reason/i.test(message))return t('invalidCorrection');
    if(/meaningful reason|at least 5/i.test(message))return t('invalidReason');
    if(/adjacent|skipped stages/i.test(message))return t('wrongStage');
    if(/already in that stage/i.test(message))return t('alreadyInStage');
    if(/document status/i.test(message))return t('invalidDocumentStatus');
    if(status===422)return t('unrecognizedError');
    return t('serverError');
  }
  function applyStatic(){
    document.documentElement.lang=locale;
    document.documentElement.dir=locale==='ar'?'rtl':'ltr';
    document.title=locale==='ar'?'UNidex · مساحة الفريق':'UNidex · Staff workspace';
    document.querySelectorAll('[data-i18n]').forEach(el=>{el.textContent=t(el.dataset.i18n)});
    document.querySelectorAll('[data-i18n-title]').forEach(el=>{el.innerHTML=t(el.dataset.i18nTitle)});
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el=>{el.placeholder=t(el.dataset.i18nPlaceholder)});
    document.querySelectorAll('[data-i18n-aria]').forEach(el=>{el.setAttribute('aria-label',t(el.dataset.i18nAria))});
    document.querySelectorAll('[data-language-toggle]').forEach(el=>{el.textContent=locale==='ar'?'English':'العربية';el.lang=locale==='ar'?'en':'ar';el.dir=locale==='ar'?'ltr':'rtl';el.setAttribute('aria-label',locale==='ar'?'Switch interface to English':'تغيير لغة الواجهة إلى العربية')});
  }
  function setLocale(next){if(!translations[next])return;locale=next;try{global.localStorage?.setItem('intakeflow.locale',next)}catch{}applyStatic()}
  global.IntakeFlowI18n={t,get locale(){return locale},setLocale,applyStatic,number,date,time,stage,documentName,program,task,owner,missingValue,status,reason,labelSeverity,rule,eventText,error,translations};
})(window);
