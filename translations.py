"""Interface texts of JackStrip PRO. English is the key; a missing text is shown in English.
New language: add a dictionary here and its name to LANGUAGES in main.py. Keep {0}, {1:.2f} and line breaks as they are.
Keys with "qt:" are the standard buttons of Qt dialogs."""

AR = {
    'Correction larger than 5 % — reprint the test page at Actual size (100 %).':
        'تصحيح أكبر من 5 %. أعد طباعة صفحة الاختبار بالحجم الفعلي (100 %).',
    'Correction X: {0} ({1} %), Y: {2} ({3} %)':
        'التصحيح الأفقي: {0} ({1} %)، الرأسي: {2} ({3} %)',
    'Over 5 %: the page was not printed at Actual size. Reprint.':
        'أكثر من 5 %: لم تُطبع الصفحة بالمقاس الفعلي (Actual size). أعد الطباعة.',
    'Over 3 %: check that "Fit to page" was off.':
        'أكثر من 3 %: تأكد أن خيار "Fit to page" كان معطلًا.',
    'Printer calibration':
        'معايرة الطابعة',
    'Printers often scale by 0.3–1 % even at "Actual size". Print the test page, measure the two rulers, and JackStrip will correct every later print on that printer.':
        'كثير من الطابعات يغيّر المقاس بنسبة 0.3–1 % حتى مع "Actual size". اطبع صفحة الاختبار وقِس المسطرتين، وسيصحح JackStrip كل طباعة لاحقة على هذه الطابعة.',
    '(no printer found)':
        '(لا توجد طابعة)',
    'Printer:':
        'الطابعة:',
    'Current:':
        'الحالة:',
    '🖨  Print test page':
        '🖨  اطبع صفحة الاختبار',
    'Step 1:':
        'الخطوة 1:',
    'Step 2:':
        'الخطوة 2:',
    'Result:':
        'النتيجة:',
    'Save calibration':
        'احفظ المعايرة',
    'Remove calibration':
        'احذف المعايرة',
    'Virtual printer: output is an exact 1:1 file, no calibration needed.':
        'طابعة افتراضية: الملف الناتج بمقاس 1:1 تمامًا ولا يحتاج إلى معايرة.',
    '<span style="color:#22C55E">Calibrated {0}</span>: X ×{1:.4f}, Y ×{2:.4f} (measured {3:.2f} / {4:.2f} mm)':
        '<span style="color:#22C55E">تمت المعايرة {0}</span>: \u200fX ×{1:.4f}، \u200fY ×{2:.4f} (القياس {3:.2f} / {4:.2f} مم)',
    '<span style="color:#FFC233">Not calibrated</span>':
        '<span style="color:#FFC233">غير معايرة</span>',
    'Measured length of the {0} mm horizontal ruler:':
        'الطول المقاس للمسطرة الأفقية ({0} مم):',
    'Measured length of the {0} mm vertical ruler:':
        'الطول المقاس للمسطرة الرأسية ({0} مم):',
    'Print calibration page (Actual size / 100 %)':
        'طباعة صفحة المعايرة (الحجم الفعلي / 100 %)',
    'Calibration':
        'المعايرة',
    'Calibration saved':
        'تم حفظ المعايرة',
    'Saved for "{0}": X ×{1:.4f}, Y ×{2:.4f}.\nPrint a project and check its 100 mm line to confirm.':
        'تم الحفظ للطابعة "{0}": \u200fX ×{1:.4f}، \u200fY ×{2:.4f}.\nاطبع مشروعًا وتأكد من خط الـ100 مم.',
    'Template library not saved':
        'لم تُحفظ مكتبة القوالب',
    'The template library could not be written:\n\n':
        'تعذرت كتابة مكتبة القوالب:\n\n',
    '◄ Side Margin':
        '\u200e◄ \u2068الهامش الجانبي\u2069',
    '◄-- Pitch --►':
        '\u200e◄-- \u2068الخطوة\u2069 --►',
    'Add New Custom Panel':
        'إضافة لوحة خاصة',
    'Model Name:':
        'اسم الموديل:',
    'Ports:':
        'المنافذ:',
    'Rows:':
        'الصفوف:',
    'Category:':
        'الفئة:',
    'Total Span (pitch × ports):':
        'الطول الكلي (الخطوة × المنافذ):',
    'Label Width:':
        'عرض الملصق:',
    'Label Height:':
        'ارتفاع الملصق:',
    'Center Gap:':
        'الفراغ الأوسط:',
    'Left Margin (before J01):':
        'الهامش الأيسر (قبل J01):',
    'Right Margin:':
        'الهامش الأيمن:',
    'e.g. "Caliper on unit #2, 18-12-2026" or datasheet URL':
        'مثال: "قياس بالكاليبر للوحة 2 بتاريخ 18-12-2026" أو رابط ورقة البيانات',
    'Data confidence:':
        'درجة الثقة:',
    'Source / notes:':
        'المصدر / ملاحظات:',
    'Model name missing':
        'اسم الموديل ناقص',
    'Type a name for the panel. Nothing has been saved yet.':
        'اكتب اسمًا للوحة. لم يُحفظ شيء بعد.',
    'Name already used':
        'الاسم مستخدم',
    '"{0}" is a built-in panel and cannot be replaced.\nChoose another name, for example "{1} (mine)".':
        '"{0}" لوحة مدمجة في البرنامج ولا يمكن استبدالها.\nاختر اسمًا آخر، مثل "{1} (mine)".',
    'Labels overlap':
        'الملصقات متداخلة',
    'The pitch is {0:.3f} mm (total span / ports). Make the label width at most {1:.2f} mm.':
        'الخطوة {0:.3f} مم (الطول الكلي / المنافذ). اجعل عرض الملصق {1:.2f} مم كحد أقصى.',
    'End labels off the strip':
        'الملصقات الطرفية خارج الشريط',
    'The end labels stick out {0:.2f} mm past the strip ends.\nMake the label width smaller or the margins larger.':
        'الملصقات الطرفية تتجاوز نهاية الشريط بمقدار {0:.2f} مم.\nصغّر عرض الملصق أو كبّر الهوامش.',
    'Source required':
        'المصدر مطلوب',
    'Measured or manufacturer data needs a source (who/how measured, or the datasheet).':
        'البيانات المقاسة أو بيانات المصنّع تحتاج إلى مصدر (من قاس وكيف، أو ورقة البيانات).',
    'Replace panel?':
        'استبدال اللوحة؟',
    'Your library already has "{0}". Replace its dimensions?':
        'مكتبتك فيها "{0}" بالفعل. هل تستبدل أبعادها؟',
    'Fine-Tune Physical Dimensions':
        'ضبط الأبعاد الفعلية',
    'This panel has its own position for every jack (irregular spacing),\nso pitch, gap and margins are fixed. Label width and height can be changed.':
        'لكل جاك في هذه اللوحة موضع خاص (مسافات غير منتظمة)،\nلذلك الخطوة والفراغ والهوامش ثابتة. يمكن تغيير عرض الملصق وارتفاعه.',
    'Jack Pitch:':
        'خطوة الجاكات:',
    'Who measured, how, when':
        'من قاس، وكيف، ومتى',
    'Also update this custom template in the library':
        'حدّث هذا القالب الخاص في المكتبة أيضًا',
    'Factory templates are protected; changes apply to this bay only.':
        'قوالب المصنع محمية. يسري التغيير على هذا الـBay فقط.',
    'The closest jacks are {0:.2f} mm apart. Make the label width at most {1:.2f} mm.':
        'أقرب جاكين بينهما {0:.2f} مم. اجعل عرض الملصق {1:.2f} مم كحد أقصى.',
    'With side margin {0:g} mm the first and last labels stick out {1:.2f} mm past the strip ends.\nMake the label width at most {2:.2f} mm, or increase the side margin.':
        'مع هامش جانبي {0:g} مم يتجاوز الملصقان الأول والأخير نهاية الشريط بمقدار {1:.2f} مم.\nاجعل عرض الملصق {2:.2f} مم كحد أقصى، أو كبّر الهامش الجانبي.',
    'FRONT VIEW  ·  {0}':
        'منظر أمامي  ·  {0}',
    'Jack distances {0} mm':
        'المسافات بين الجاكات {0} مم',
    'First jack {0:g} mm, last jack {1:.4g} mm from the strip ends':
        'أول جاك {0:g} مم وآخر جاك {1:.4g} مم من طرفي الشريط',
    'Pitch {0:.2f} mm':
        'الخطوة {0:.2f} مم',
    'Side margin {0:g} mm':
        'الهامش الجانبي {0:g} مم',
    'Left margin {0:g} mm   ·   Right margin {1:g} mm':
        'الهامش الأيسر {0:g} مم   ·   الهامش الأيمن {1:g} مم',
    'Label {0:g} × {1:g} mm':
        'الملصق \u2066{0:g} × {1:g}\u2069 مم',
    'Strip {0:.1f} mm':
        'الشريط {0:.1f} مم',
    'Centre gap {0:g} mm':
        'الفراغ الأوسط {0:g} مم',
    '⚠ strip wider than 450 mm rack opening':
        '⚠ الشريط أعرض من فتحة الراك 450 مم',
    'Row {0} · Line {1} · {2}\n{3}':
        'الصف {0} · السطر {1} · {2}\n{3}',
    '(empty)':
        '(فارغ)',
    'Find panel':
        'البحث عن لوحة',
    'Product code (48-4741), words (bantam 2x48) or type and words (V 2x32, N rj45)':
        'كود المنتج (48-4741) أو كلمات (bantam 2x48) أو حرف النوع مع كلمات (V 2x32 أو N rj45)',
    'Use this panel':
        'استخدم هذه اللوحة',
    '   ·   rows: {0}':
        '   ·   الصفوف: {0}',
    'No panel found. Try fewer words, or measure the panel and add it with ➕ Add panel.':
        'لم يتم العثور على لوحة. جرّب كلمات أقل، أو قِس اللوحة وأضفها من ➕ إضافة لوحة.',
    'strip {0:g} × {1:g} mm':
        'الشريط \u2066{0:g} × {1:g}\u2069 مم',
    'This product has {0} rows; a bay holds {1}. Use a second bay for the others.':
        'لهذا المنتج {0} صفوف، والـBay يتسع لـ{1}. استخدم Bay ثانيًا لبقية الصفوف.',
    'The dealer lists more than one strip template for this product. Compare a test strip with the panel.':
        'لدى المورّد أكثر من قالب شريط لهذا المنتج. قارن شريط اختبار باللوحة.',
    'Wiring schedule':
        'جدول التوصيل',
    'All bays':
        'كل الـBays',
    'Row A = sources, row B = destinations':
        'الصف A مصادر، والصف B وجهات',
    'For panels with two strips. Clear it if this panel is wired the other way round or without a fixed direction.':
        'للوحات ذات الشريطين. ألغِه إذا كان توصيل اللوحة معكوسًا أو بلا اتجاه ثابت.',
    'Text before the number, for example V or DSNG-A':
        'النص قبل الرقم، مثل V أو DSNG-A',
    'Number cables':
        'رقّم الكابلات',
    'Gives the next free numbers to jacks without a cable number: the selected rows, or all rows shown':
        'يعطي الأرقام المتاحة التالية للجاكات التي بلا رقم كابل: الصفوف المحددة، أو كل الصفوف المعروضة',
    'Cable prefix':
        'بادئة الكابل',
    'from':
        'من',
    'Excel: only jacks with a label, cable number or device':
        'Excel: فقط الجاكات التي لها ملصق أو رقم كابل أو جهاز',
    'Keep in project':
        'احفظ في المشروع',
    '📊  Export Excel…':
        '📊  تصدير Excel…',
    '{0} jacks  ·  {1} cable numbers in the project  ·  Ctrl+C / Ctrl+V copy and paste cells, also with Excel  ·  Delete clears cells':
        'الجاكات: {0}  ·  أرقام الكابلات في المشروع: {1}  ·  \u200fCtrl+C / Ctrl+V لنسخ الخلايا ولصقها، ومع Excel أيضًا  ·  \u200fDelete لمسح الخلايا',
    '⚠ {0} cable number(s) used more than once: ':
        '⚠ أرقام كابلات مكررة ({0}): ',
    'Nothing to export':
        'لا يوجد ما يُصدَّر',
    'No jack has a label, a cable number or a device.':
        'لا يوجد جاك له ملصق أو رقم كابل أو جهاز.',
    'Export wiring schedule':
        'تصدير جدول التوصيل',
    'Exported':
        'تم التصدير',
    '{0} jacks written to\n{1}':
        'كُتب {0} جاك في\n{1}',
    'Error':
        'خطأ',
    '{0}\n\nIf the file is open in Excel, close it and try again.':
        '{0}\n\nإذا كان الملف مفتوحًا في Excel، أغلقه وحاول مرة أخرى.',
    'Fill labels ({0})':
        'تعبئة الملصقات ({0})',
    'Row {0} · Line {1} · from J{2:02d}':
        'الصف {0} · السطر {1} · من J{2:02d}',
    '{0} label(s): {1}. Select several labels first to fill only those.':
        'عدد الملصقات {0}: {1}. لتعبئة ملصقات معينة فقط، حددها أولًا.',
    'Numbered series':
        'ترقيم متسلسل',
    'From a list':
        'من قائمة',
    '# is the number, ## is 01, 02 …':
        '# تعني الرقم، و ## تعني 01 و 02 …',
    '2 = every number on two labels, for L / R pairs':
        '2 = كل رقم على ملصقين، لأزواج L / R',
    'Text  (# = number)':
        'النص  (# = الرقم)',
    'First number':
        'أول رقم',
    'Step':
        'مقدار الزيادة',
    'Labels per number':
        'عدد الملصقات لكل رقم',
    'How many labels':
        'عدد الملصقات',
    'One name per line. An Excel column can be pasted here.':
        'اسم واحد في كل سطر. يمكن لصق عمود من Excel هنا.',
    'Fill':
        'تعبئة',
    'Preview:  ':
        'معاينة:  ',
    '\n⚠ {0} name(s) do not fit':
        '\n⚠ عدد الأسماء التي لا تتسع: {0}',
    'nothing to fill':
        'لا يوجد ما يُعبَّأ',
    'Line 1 (Group)':
        'السطر 1 (المجموعة)',
    'Line 2 (Port)':
        'السطر 2 (المنفذ)',
    'Shows which line of the selected label is being edited':
        'يبيّن أي سطر من الملصق المحدد يجري تعديله',
    'Auto':
        'تلقائي',
    'Font size (Auto = fit to label)':
        'حجم الخط (تلقائي = حسب الملصق)',
    'Bold':
        'عريض',
    'Italic':
        'مائل',
    '  Top colour':
        '  اللون',
    '2 Lines':
        'سطران',
    '1 Line':
        'سطر واحد',
    '🔢  Fill':
        '🔢  تعبئة',
    'Number labels (CAM 1, CAM 2 …) or fill them from a list  (Ctrl+L)':
        'ترقيم الملصقات (CAM 1، CAM 2 …) أو تعبئتها من قائمة  (Ctrl+L)',
    '🔗  Merge':
        '🔗  دمج',
    'Merge selected adjacent labels (Ctrl+M)':
        'دمج الملصقات المتجاورة المحددة (Ctrl+M)',
    '✂  Split':
        '✂  فصل',
    'Split merged label (Ctrl+Shift+M)':
        'فصل الملصق المدمج (Ctrl+Shift+M)',
    '⚙  Adjust':
        '⚙  ضبط',
    'Fine-tune physical dimensions of this panel':
        'ضبط الأبعاد الفعلية لهذه اللوحة',
    'Target':
        'الهدف',
    'Typography':
        'الخط',
    'Label':
        'الملصق',
    'Cells':
        'الخلايا',
    'Panel model':
        'موديل اللوحة',
    'Enter: next label  ·  Shift + click: range  ·  Ctrl+A: whole row':
        'الملصق التالي: Enter  ·  مجموعة: \u2066Shift + click\u2069  ·  الصف كله: Ctrl+A',
    '🔎  Find panel':
        '🔎  بحث عن لوحة',
    'Find a panel by product code or by words  (Ctrl+F)':
        'ابحث عن لوحة برقم المنتج أو بالكلمات  (Ctrl+F)',
    'Zoom out  (Ctrl+-)':
        'تصغير العرض  (Ctrl+-)',
    'Zoom: click for 100 %  (Ctrl+0).  Ctrl + mouse wheel zooms at the pointer':
        'التكبير: انقر للعودة إلى 100 %  (Ctrl+0).  \u200fCtrl + عجلة الماوس للتكبير عند المؤشر',
    'Zoom in  (Ctrl++)':
        'تكبير العرض  (Ctrl++)',
    'LIVE TEXT EDITOR':
        'محرر النص المباشر',
    'Nothing selected':
        'لم يُحدد شيء',
    'Click any label on the panel to edit its text here…':
        'انقر أي ملصق على اللوحة لتعديل نصه هنا…',
    '{0}   ·   {1}   ·   {2}   ·   {3}   ·   {4} × {5} ports   ·   strip {6:.1f} mm':
        '{0}   ·   {1}   ·   {2}   ·   {3}   ·   \u2066{4} × {5}\u2069 منفذ   ·   الشريط {6:.1f} مم',
    '{0} label(s) selected':
        'الملصقات المحددة: {0}',
    'Label top colour':
        'لون أعلى الملصق',
    'Merge blocked':
        'تعذر الدمج',
    'Cannot merge across the centre gap (between J{0:02d} and J{1:02d}).\nThe label strip is physically split there. Affected: {2}':
        'لا يمكن الدمج عبر الفراغ الأوسط (بين J{0:02d} و J{1:02d}).\nالشريط مقسوم فعليًا هناك. المتأثر: {2}',
    'Row {0} - Line {1} (J{2:02d})':
        'الصف {0} - السطر {1} (J{2:02d})',
    'Pasted':
        'تم اللصق',
    '{0} label(s) filled. {1} more did not fit after the selected label.':
        'الملصقات المعبأة: {0}. لم يتسع المكان بعد الملصق المحدد لعدد {1} آخر.',
    'Jack<span style="color:#22D3EE;">Strip</span>':
        'Jack<span style="color:#22D3EE;">Strip</span>',
    'PRO  ·  {0}':
        'PRO  ·  {0}',
    '📁  New':
        '📁  جديد',
    'New project':
        'مشروع جديد',
    '📂  Open':
        '📂  فتح',
    'Open a JackStrip project (.jackstrip)':
        'فتح مشروع JackStrip \u200f(.jackstrip)',
    '💾  Save':
        '💾  حفظ',
    'Save project':
        'حفظ المشروع',
    'Save as, recent projects':
        'حفظ باسم، وآخر المشاريع',
    '📥  Import':
        '📥  استيراد',
    'Import labels from Excel':
        'استيراد الملصقات من Excel',
    '📊  Export':
        '📊  تصدير',
    'Export labels to Excel':
        'تصدير الملصقات إلى Excel',
    '📋  Wiring':
        '📋  التوصيل',
    'Wiring schedule: signal, cable number and device of every jack, with Excel export':
        'جدول التوصيل: الإشارة ورقم الكابل والجهاز لكل جاك، مع تصدير إلى Excel',
    'Undo':
        'تراجع',
    'Redo':
        'إعادة',
    '➕  Add panel':
        '➕  إضافة لوحة',
    'Add a custom panel template to the library':
        'إضافة قالب لوحة خاص إلى المكتبة',
    '🗑  Delete model':
        '🗑  حذف الموديل',
    "Delete the current tab's custom template from the library":
        'حذف القالب الخاص المستخدم في الـBay الحالي من المكتبة',
    '🖨  Print / Export PDF':
        '🖨  طباعة / PDF',
    'Print preview, print or save as PDF':
        'معاينة الطباعة، ثم الطباعة أو الحفظ كملف PDF',
    '📐  Calibrate':
        '📐  معايرة',
    'Calibrate a printer so prints are exact (per printer)':
        'معايرة الطابعة حتى تكون المقاسات دقيقة (لكل طابعة)',
    'Language and theme':
        'اللغة والمظهر',
    'Paper size for Print / Export PDF (landscape).\nA4: 297 mm wide · A3: 420 mm wide.\nA3: full-width 19" strips are printed whole, rotated diagonally (true size).\nA4: strips wider than the page are printed in two halves (Left / Right).':
        'حجم الورق للطباعة / PDF (بالعرض).\nA4: عرض 297 مم · A3: عرض 420 مم.\nA3: شرائط 19 بوصة الكاملة تُطبع قطعة واحدة مائلة بالمقاس الحقيقي.\nA4: الشرائط الأعرض من الصفحة تُطبع نصفين (يسار / يمين).',
    'Number of patch bays in this project':
        'عدد الـBays في هذا المشروع',
    'Project':
        'المشروع',
    'Edit':
        'تعديل',
    'Excel':
        'Excel',
    'Template library':
        'مكتبة القوالب',
    'Bays':
        'Bays',
    'Output':
        'الإخراج',
    'Untitled':
        'بلا اسم',
    'Save as…\tCtrl+Shift+S':
        'حفظ باسم…\tCtrl+Shift+S',
    'No recent projects':
        'لا توجد مشاريع حديثة',
    'Recover unsaved work':
        'استعادة عمل غير محفوظ',
    'JackStrip did not close normally. Unsaved work from {0} was found:\n{1}\n\nOpen it now? "No" deletes this copy; your saved project file is not changed either way.':
        'لم يُغلق JackStrip بشكل طبيعي. وُجد عمل غير محفوظ من {0}:\n{1}\n\nهل تفتحه الآن؟ "لا" تحذف هذه النسخة. ملف مشروعك المحفوظ لا يتغير في الحالتين.',
    'a project that was never saved':
        'مشروع لم يُحفظ من قبل',
    'Language':
        'اللغة',
    'Theme':
        'المظهر',
    '🖨 no printer':
        '🖨 لا توجد طابعة',
    '🖨 {0}: file output, exact 1:1':
        '🖨 {0}: إخراج إلى ملف، 1:1 تمامًا',
    '🖨 {0}: calibrated ✓':
        '🖨 {0}: معايرة ✓',
    '🖨 {0}: not calibrated (📐 Calibrate)':
        '🖨 {0}: غير معايرة (📐 معايرة)',
    '{0}   ·   Paper {1} landscape   ·   Template library: {2} models':
        '{0}   ·   الورق {1} بالعرض   ·   مكتبة القوالب: {2} موديل',
    'Custom templates file: ':
        'ملف القوالب الخاصة: ',
    ' (not created yet)':
        ' (لم يُنشأ بعد)',
    'Confirm Exit':
        'تأكيد الخروج',
    'Do you want to save changes before exiting?':
        'هل تريد حفظ التغييرات قبل الخروج؟',
    '  Bay {0:02d}  ':
        '  Bay {0:02d}  ',
    'New Project':
        'مشروع جديد',
    'Save current project before creating a new one?':
        'هل تحفظ المشروع الحالي قبل إنشاء مشروع جديد؟',
    'Panel saved':
        'تم حفظ اللوحة',
    '"{0}" is in your library.\n\nUse it for {1} now? The label texts are kept.':
        '"{0}" موجودة الآن في مكتبتك.\n\nهل تستخدمها في {1} الآن؟ نصوص الملصقات تبقى كما هي.',
    'Warning':
        'تنبيه',
    'Cannot delete default system templates!':
        'لا يمكن حذف قوالب البرنامج الأساسية!',
    'Not in library':
        'غير موجودة في المكتبة',
    '"{0}" exists only inside this project (imported or already deleted), so there is nothing to delete from the template library.':
        '"{0}" موجودة داخل هذا المشروع فقط (مستوردة أو محذوفة سابقًا)، فلا يوجد ما يُحذف من مكتبة القوالب.',
    'Confirm Delete':
        'تأكيد الحذف',
    'Are you sure you want to delete template "{0}"?':
        'هل تريد حذف القالب "{0}"؟',
    'Success':
        'تم',
    'Template deleted successfully!':
        'تم حذف القالب.',
    'Save':
        'حفظ',
    'Not saved':
        'لم يُحفظ',
    'The project could not be saved:\n{0}\n\nChoose another place with Save as (Ctrl+Shift+S).':
        'تعذر حفظ المشروع:\n{0}\n\nاختر مكانًا آخر من "حفظ باسم" \u200f(Ctrl+Shift+S).',
    'Saved: {0}':
        'تم الحفظ: {0}',
    'Open Project':
        'فتح مشروع',
    'Save current project before opening another?':
        'هل تحفظ المشروع الحالي قبل فتح مشروع آخر؟',
    'Open':
        'فتح',
    'Opened: {0}':
        'تم الفتح: {0}',
    'The file contains no bays.':
        'لا توجد Bays في الملف.',
    'Bays skipped':
        'تم تجاوز بعض الـBays',
    '{0} bay(s) beyond the {1}-bay limit were not loaded.':
        'لم يُحمَّل {0} من الـBays لأن الحد الأقصى {1}.',
    'Failed to load project:\n{0}':
        'تعذر فتح المشروع:\n{0}',
    'Export Excel':
        'تصدير Excel',
    'Exported!':
        'تم التصدير.',
    'Import Excel':
        'استيراد Excel',
    'Importing replaces the current project. Save it first?':
        'الاستيراد يستبدل المشروع الحالي. هل تحفظه أولًا؟',
    'Import':
        'استيراد',
    'No bay sheets found in this workbook.':
        'لا توجد أوراق Bay في هذا الملف.',
    'Sheets skipped':
        'تم تجاوز بعض الأوراق',
    '{0} sheet(s) beyond the {1}-bay limit were not imported.':
        'لم تُستورد {0} من الأوراق لأن الحد الأقصى {1}.',
    'Imported!':
        'تم الاستيراد.',
    '… and {0} more':
        '… و {0} أخرى',
    'Unverified dimensions':
        'أبعاد غير موثقة',
    '{0} bay(s) use dimensions that are not manufacturer data or a recorded measurement:\n\n{1}{2}\n\nLabels may not line up. Print a single test strip first, or confirm the dimensions in ⚙ Adjust (Data confidence = Measured).\n\nContinue to print preview?':
        'عدد الـBays بأبعاد ليست من المصنّع ولا من قياس مسجل: {0}\n\n{1}{2}\n\nقد لا تقع الملصقات فوق الجاكات. اطبع شريط اختبار واحدًا أولًا، أو أكّد الأبعاد من ⚙ ضبط (درجة الثقة = مقاسة).\n\nهل تتابع إلى معاينة الطباعة؟',
    'Text does not fit':
        'النص لا يتسع',
    '{0} label(s) have text too long for the printed label even at the minimum size:\n\n{1}\n\nShorten the text, merge cells, or reduce the manual font size.':
        'عدد الملصقات التي لا يتسع نصها حتى بأصغر حجم: {0}\n\n{1}\n\nاختصر النص، أو ادمج الخلايا، أو صغّر حجم الخط اليدوي.',
    'Manufacturer data':
        'بيانات المصنّع',
    'Measured':
        'مقاسة',
    'Estimated / unverified':
        'تقديرية / غير موثقة',
    'Modified in this project':
        'معدّلة في هذا المشروع',
    'Audio':
        'صوت',
    'Video':
        'فيديو',
    'Network / Data':
        'شبكة / بيانات',
    'Custom':
        'خاصة',
    'Fibre':
        'ألياف ضوئية',
    'Power':
        'طاقة',
    'All':
        'الكل',
    'There are no power panels yet. Measure yours and add it with ➕ Add panel, category Power.':
        'لا توجد لوحات طاقة بعد. قِس لوحتك وأضفها من ➕ أضف لوحة بفئة طاقة.',
    'Intercom':
        'إنتركم',
    'Jack':
        'الجاك',
    'Group':
        'المجموعة',
    'Direction':
        'الاتجاه',
    'Signal':
        'الإشارة',
    'Cable no.':
        'رقم الكابل',
    'Device / connector':
        'الجهاز / الموصل',
    'Notes':
        'ملاحظات',
    'Paired jack':
        'الجاك المقابل',
    'Source':
        'مصدر',
    'Destination':
        'وجهة',
    'Dark':
        'غامق',
    'Light':
        'فاتح',
    'As in Windows':
        'مثل Windows',
    'Side margin = strip end → edge of the first jack cell (cell width = pitch).\nNegative when the end jacks sit closer to the strip ends than half a pitch (e.g. D-sub, XLR panels):\nthen make the label width narrower so the end labels stay on the strip.':
        'الهامش الجانبي = من طرف الشريط إلى حافة خلية أول جاك (عرض الخلية = الخطوة).\nيكون سالبًا عندما يكون الجاك الطرفي أقرب إلى طرف الشريط من نصف الخطوة (مثل لوحات D-sub و XLR):\nعندها صغّر عرض الملصق حتى تبقى الملصقات الطرفية داخل الشريط.',
    'qt:OK':
        'موافق',
    'qt:Cancel':
        'إلغاء',
    'qt:Save':
        'حفظ',
    'qt:Discard':
        'عدم الحفظ',
    'qt:Yes':
        'نعم',
    'qt:No':
        'لا',
    'qt:Close':
        'إغلاق',
    "qt:Don't Save":
        'عدم الحفظ',
}

TRANSLATIONS = {'ar': AR}
