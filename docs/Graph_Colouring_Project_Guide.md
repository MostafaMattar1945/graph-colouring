# **دليل مشروع Graph Colouring Problem Solver** 

Backtracking  •  Genetic Algorithm  •  Memetic Algorithm AI310 / CS361 — Artificial Intelligence — Fall 2026 كامل للتطبيقSimulation •  أعضاء(: الفكرة والمتطلبات • توزيع المهام6) دليل الفريق اتكتب مخصوص للدليل دهreference  طالعة من تشغيل فعلي لكودSimulation األرقام في الـ 

1 / 37  •  Graph Colouring Problem Solver — Team Guide 

## **المحتويات** 

Project Overview & Team Requirements **:الجزء األول** .1 وإزاي بيشتغلوا مع بعضalgorithms 3  الـ1.3 •  األهداف والمتطلبات1.2 •  الفكرة ببساطة1.1 وإيه اللي مطلوب نبنيهWorkflow  الـ1.5 • 6  المعرفة واألدوات المطلوبة من كل الـ1.4 .2 أعضاء6  توزيع المهام بالعدل على الـ **:الجزء التاني** 

( )أهم حاجة في اليوم األولInterface Contract  الـworkload • 2.2  مبادئ التوزيع والـ2.1 M1 … M6 (tasks / knowledge / steps / deliverables / dependencies / : كارت كل عضو2.3 

checklist) 

الـ2.6 • : كل واحد يفهم المشروع كلهpapers • 2.5 Cross-training  والـReport  ملكية أجزاء الـ2.4 وطريقة الشغلTimeline Complete Project Simulation **:الجزء التالت** .3 

اللي بيحصل جوه السيستم3.3 •  مواد7  السيناريو: جدول امتحانات3.2 • ؟dataset  هل محتاجين3.1 

خطوة بخطوة 

Backtracking trace • 3.5 GA • 3.6 MA • 3.7 Performance comparison • 3.8 3.4 شكل التطبيق النهائيParameter tuning • 3.9 Skeleton code • Final submission checklist • Glossary **:مالحق** .4 

**إزاي تقرأ الدليل ده؟** (. الجزء التاني: اقرأ كارتكdiscussion الكل يقرأ الجزء األول والتالت كامل )ده اللي هيتسألوا فيه في الـ .بتفصيل، وبعدين اقرأ كروت الباقيين بسرعة عشان تعرف مين هيديك إيه ومين محتاج منك إيه 

2 / 37  •  Graph Colouring Problem Solver — Team Guide 

## **Project Overview & Team :الجزء األول Requirements** 

**الفكرة ببساطة1.1** vertex . المطلوب نلوّن كل `edges` وخطوط بين بعضها اسمها `vertices` : مجموعة نقط اسمها **graph** عندنا ، وبأقل عدد ألوان ممكن. أقل عدد ألوان بيكفي اسمه **ميبقوش نفس اللونedge ين بينهمvertex أي** بحيث .χ(G)  ونكتبه `chromatic number` **(Simulation مثال من الحياة )هنستخدمه في الـ** )مينفعشedge  يبقى بينهم . لو فيvertex = **طالب مسجّل في مادتين مادة** جدول امتحانات: كل . نحتاجهاslots ( لالمتحان. أقل عدد ألوان = أقل عددslot)  = ميعاد **لون** لمتحانين في نفس الميعاد(. كل **ا** .compilers  في الـregisters أمثلة تانية: توزيع ترددات الراديو على أبراج الموبايل، تلوين الخرائط، وتوزيع الـ 

|**معناه**|**المصطلح**|
|---|---|
|. طرفيه بنفس اللونedge  له لون، ومفيشvertex كل|`Valid colouring`|
|.valid  معناه الحلconflicts = 0  طرفيه نفس اللون )يعني مخالفة(. عدد الـedge|`Conflict`|
|.(k-1 … 0  لون بس )األلوانk تلوين مسموح فيه بـ|`k-colouring`|
|.valid colouring  ينفع معاهk أصغر|`Chromatic number`<br>`χ(G)`|
|χ ≤ ، وبنعرف إنgraph = Δ  في الـdegree . أكبرvertex  الداخلة علىedges عدد الـ<br>.Δ+1|`Degree`|
|معناهاm  حجمهاclique . وأيχ ≥ 3  كلهم متوصلين ببعض( معناه3 vertices) triangle أي<br>.χ ≥ m|`Lower bound`|
||**ليه المشكلة صعبة؟**|
|سريع معروف يضمن الحل األمثل لكلalgorithm : مفيش<br>`NP-hard`هيGraph C<br>أساليب مختلفة ويقارن بينهم: طريقة دقيقة3   ان كده المشروع بيستخدم<br>.(MA  وGA)  قتين تقريبيتين ذكيتين|olouring Problem الـ<br>الكبيرة. عش   graphs الـ<br>( وطري  Backtracking)|



3 / 37  •  Graph Colouring Problem Solver — Team Guide 

**( األهداف والمتطلبات )من ملف المشروع1.2** 

**Python** ، وتسليمAI  األساسية في الـalgorithms الهدف العام للمشروع )حسب التعليمات(: تطبيق األفكار والـ . التقييم بيبقى على: تعقيد المشكلة وصحة الـdiscussion  معWeek 12/13  في **project + Documentation** ، وصحةdesign diagrams  والـanalysis ، صحة الـdocumentation  والـexperiments ، جودة الـalgorithms .implementation الـ 

|**سؤول**|**الم**|**يعني إيه عمليًا**|**المتطلب**<br>**(Requirement)**|**#**|
|---|---|---|---|---|
|M5|M1|بإيده )وكمان نضيفedges  وvertices المستخدم يكتب<br>وتحميل ملف(. الزمpresets  وrandom generator<br>. ورسائل خطأ واضحةvalidation|`User-Defined Graphs`|1|
||M2|يرجعconflict  بيجرّب ألوان بالترتيب، ولما يحصلalgorithm<br>معينk  وبيثبت إنvalid colouring (. بيدّيbacktrack)<br>.مينفعش|`Backtracking`|2|
|M4|M3|generations  بتتطور عبرcolourings  منpopulation<br>local  يضيفMA . الـ(selection, crossover, mutation)<br>. على كل ابنsearch|`GA & MA`|3|
||M5|، تظبطalgorithm ، تختارgraph واجهة تدخّل فيها<br>.Run ، وتدوسparameters|`User Interface`|4|
||M5|. مقارنة+ convergence plot +  باأللوانgraph رسم الـ|`Solution`<br>`Visualisation`|5|
||M6|+ ( )عدد األلوان اللي اتالقىchromatic number<br>.computational time (+ steps/generations/conflicts)|`Performance Metrics`|6|
|M4|M5<br>M6|, … ويشوفpopulation size, mutation rate المستخدم يغيّر<br>.report التأثير. ونعمل تجارب تثبت ده في الـ|`Parameter Tuning`|7|



### **وإزاي بيشتغلوا مع بعضalgorithms 3  الـ1.3** 

**— الطريقة الدقيقةBacktracking Search (أ** 

- : لو اللون مش مستخدم عند أي جارk-1..0  نجرّب األلوانvertex  واحد ورا التاني. لكلvertices  نلوّن الـ **:الفكرة** . اللي قبله ونغيّر لونهvertex  للـ **(backtrack) نرجع** → → نثبّته وننتقل للي بعده. لو مفيش وال لون ينفع 

. بنسيب الفرع ده كله ومنكمّلش فيهconflict  أول ما اللون يعمل **:Pruning** . الحقيقيχ  مينفعش« يبقى فعالً مينفعش. ده بيطلّعk» ؛ لو قال%100  دقيق **:نقطة قوة** الكبيرة )هنشوف ده باألرقامgraphs ، فبيبطّأ جدًا مع الـ `k`<sup>`n`</sup> في أسوأ حالة عدد لت بيبقى **ا** لحتم **ا :نقطة ضعف** 

.(3.7 في 

4 / 37  •  Graph Colouring Problem Solver — Team Guide 

من الـk ، بداية الـ `symmetry breaking` ،( )األعلى األولdegree  بالـvertices  ترتيب الـ **:تحسينات مفيدة** 

.lower bound، `timeout` 

**— البحث التطوريGenetic Algorithm (GA) (ب** 

(4  و3  وsections 2 :)مأخوذ من محاضرة الدكتور 

وvertices 7 . مثال لـi  رقمvertex  = لون الـi  رقم `gene` ، وvertices  طولها عدد الـ **Chromosome:** list 

.k=3: `[2,0,0,2,1,0,0]` 

⇒  أقلconflicts .( من المحاضرةsection 4.2  )نفس الصيغة في **Fitness:** `1 / (1 + conflicts)` .valid  ⇒ الحلconflicts=0 ⇒ fitness=1  أعلى. لماfitness 

.( ) لتنين موجودين في المحاضرة **ا** `roulette wheel` أو **Selection:** `tournament` 

. — نقطة قطع، لبن ياخد بداية من األب وباقي الجينات من األم **ا Crossover:** `one-point` .(mutation rate)  صغيرةprobability  جين يتغيّر للون عشوائي بـ **:Mutation** 

. أحسن واحد أو اتنين بيعدّوا للجيل الجاي زي ما هم **:Elitism** .generations (patience) ، أو مفيش تحسن لعددgeneration ، أو آخر **Stopping:** conflicts=0 

مفيش ضمان؛ ممكن يقف عند حل فيه **:نقطة ضعف** . كبيرةgraphs  سريع نسبيًا وبيشتغل على **:نقطة قوة** .( في المحاضرة `premature convergence` — section 8.3)  أكبر من األمثلk  أو يحتاجconflicts 

**Memetic Algorithm (MA) — GA + Local Search (ج** 

: **بس كل ابن جديد بياخد »تعليم شخصي« قبل ما يدخل الجيل الجاي** ، بالظبطGA  هو نفس الـMA الـ ، جرّب كل األلوان وانقله للون الليconflict  عليهvertex . في مشروعنا: لكل `local search` (hill-climbing) .(max iterations  مع جيرانه، وكرر لحد ما مفيش تحسن )أوconflicts بيعمل أقل 

**exploitation** بيعملlocal search  )بيدور في أماكن مختلفة(، والـ **global exploration** بيعملGA الـ `local` لوحده بيتعلق فيhill-climbing :)بيصلّح الحل اللي في إيده(. الدمج ده في المحاضرة نفسها اتشرح كفكرة . بتساعده يهرب منهpopulation ، والـ `maximum` 



<!-- Start of picture text -->
nee L Fitness L L Crossover L Mutation || New generation<br>Nearaonl = 1(1+conflicts) (one-point) {random colour) ‘+ elitism<br>GA = blue boxes only<br>MA = blue boxes + red box MA ONLY: Local search<br>Stop when conflicts = 0 {(hill-climbing) on each child<br>or max generations<br><!-- End of picture text -->

( )الصندوق األحمرMA  )الصناديق الزرقا( وإضافة الـGA  — حلقة الـFigure 1 

5 / 37  •  Graph Colouring Problem Solver — Team Guide 

**بيشتغلوا مع بعض في المشروع؟3 د( إزاي الـ** 

|**بيدّي إيه؟**|**دوره في المشروع**|**Algorithm**|
|---|---|---|
|+ حل أمثل|، الصغيرة/المتوسطةgraphs  الحقيقي للـχ  بيطلّع**:Ground truth**|**Backtracking**|
|steps/backtracks|.testing . وبنستخدمه كمان في الـGA/MA فنقيس عليه جودة||
|+ حل جيد|أكبر، بس بدونgraphs  سريع وبيتعامل مع**:Baseline heuristic**|**GA**|
|convergence history|.ضمان||
|+ حل أفضل|، غالبًا جودتهGA + local search  نفس الـ**:Improved heuristic**|**MA**|
|convergence history|. أغلىgeneration  لكن كلpopulation أعلى بنفس حجم الـ||



(، فالمقارنة بينهم2.2  فيcontract  )الـ **Result نفس شكل الـ** وبيرجّعوا **Graph نفس الـ** التالتة بياخدوا 

. بيعرضهم بنفس الطريقةUI عادلة والـ 

- ، ومبيكتبهاش تانيGA (selection, crossover, mutation)  بتاعة الـoperators  لـ **import** بيعملMA الـ 

   - . بس. ده بيخلّي المقارنة علميةlocal search  هو الـMA  وGA يعني الفرق بين 

**؟chromatic number  بيالقوا الـMA  وGA إزاي** 

(. عشان نوصل ألقلconflicts = 0  ألوان؟« )يعني بيدوّروا علىk  بيجاوبوا على سؤال: »هل ينفع نلوّن بـGA/MA الـ 

: بنكررk 

- `for k in range(lower_bound, upper_bound + 1):       # e.g. 3 ... Δ+1 best = run_evolution(graph, k)                    # GA or MA with genes in 0..k-1 if best.conflicts == 0: return k, best                                # first k that works = our chromatic number estimate return fallback (greedy colouring)                    # if nothing found (rare)` 

، ويقدر برضه يعملlower bound  يقدر يبدأ من الـM3 . بيفشلk=2  عشان نوضّح إنk=2  بتاعنا بدأنا منSimulation ملحوظة: في الـ .report  وينزل(. أي طريقة مقبولة بشرط توضّحها في الـupper bound العكس )يبدأ من الـ 

### **قبل ما نبدأ6  المعرفة واألدوات المطلوبة من كل الـ1.4** 

**قاعدة مهمة** 

مش على جزئه بس، والتعليمات بتقول إن كل األعضاء  بيبقى مع كل عضو علىdiscussion الـ **المشروع كله** 

.الزم يساهموا في كل المراحل. فالجدول ده »الحد األدنى« لكل واحد فيكم 

|**فين تتعلمه**|**الزم تعرف إيه بالظبط**|**الموضوع**|
|---|---|---|
|Python محاضرات/البات|functions, classes,<br>`dict / list / set` , recursion,|Python|
||`random.seed` ، ،، قراءة ملفات<br>`dataclass` , type hints||
||.<br>`time.perf_counter`||



6 / 37  •  Graph Colouring Problem Solver — Team Guide 

|Graph» قسم<br>« فيImplementation<br>class) ملف الدكتور<br>(<br>`Graph`|،( → جيرانهdict: vertex) vertex, edge,<br>`adjacency list`<br>.degree، graph undirected|Graph basics|
|---|---|---|
|هنا1.1 القسم|triangle ⇒) valid colouring, conflicts, χ, lower/upper bound<br>.(χ ≤ Δ+1 ، و≥3|Graph colouring<br>concepts|
|Search / محاضرات<br>CSP|.، إزاي ترجع خطوة، ليه التعقيد أُسّيpruning ، فكرة الـrecursion|Backtracking|
|فيSections 2, 3, 4<br>notebook الـ|`chromosome, gene, allele, population, fitness,`<br>`selection (roulette/tournament), one-point`<br>`crossover, mutation, elitism, stopping criteria,`<br>`run_ga loop`|GA components|
|Section 8|`premature convergence` ، ، غلطfitness ، سيئencoding<br>.( أو عالي أويmutation=0)  غلطparameters|GA pitfalls|
|Section 1.3|local تتحرك للجار األحسن لحد ما مفيش تحسن؛ ممكن تتعلق في<br>.maximum|Hill-climbing /<br>local search|
|Section 2.3|crossover = exploitation، mutation/randomness =<br>.exploration|Exploration vs<br>Exploitation|
|section 5.3 +<br>Activities 1–3|مختلفة ونحسب المتوسط، ونقيسseeds  بـrun نشغّل أكتر من<br>.الوقت صح|Experiments       ّ|



**(Tools) األدوات** 

|**الستخدام**|**األداة**|
|---|---|
|.(لغة المشروع )إجباري حسب التعليمات|+Python 3.10|
|.plots ( ورسم الـ<br>`nx.draw_networkx`باأللوان )والمحاضرة نفسها استخدمتgraph رسم الـ|`networkx`+<br>`matplotlib`|
|. القرار يتاخدdependencies  مفيش فيهTkinter  أسرع في البناء وأشيك؛UI. Streamlit الـ<br>.في اليوم األول|( )مقترح<br>`Streamlit`<br>`Tkinter`أو|
|معpandas  )والمحاضرة استخدمتCSV جداول المقارنة وتصدير<br>.(<br>`from_pandas_edgelist`|`pandas`|
|.unit tests الـ|`pytest`|
|. قبل الدمجPull Request ، لكل عضوbranch ، واحدrepo|`Git + GitHub`|
|.( موحّد )اختياريIDE|VS Code|



```
pip install networkx matplotlib pandas streamlit pytest
streamlit run app.py
```

7 / 37  •  Graph Colouring Problem Solver — Team Guide 

#### **مالحظات مهمة على كود الدكتور** 

**generic** ( `create_population_int, tournament_selection,` في المحاضرةGA كود الـ عندناgene range (. فكرته نفسها هي اللي هنستخدمها: الـ `one_point_crossover, mutate_int, run_ga` .. افهموه واكتبوه بإيديكم على مشكلتنا `0..k-1` = )كلper-gene mutation . إحنا ممكن نعملprobability  بـ  في المحاضرة بيغيّر **جين واحد** `mutate_int` الـ .جين له احتمال(؛ لتنين مقبول، بس الزم تقولوا اخترتوا إيه وليه **ا** vertex1 →)  في اتجاه واحد بسedge  بيضيف الـ `add_edge` ، بتاع المحاضرةclass `Graph` في **:M1 تنبيه لـ self-loop** ( `"c": [..., "c",` فيهgraph  غير الموجّه الزم لتنين. وكمان مثال الـgraph (. في الـvertex2 **ا** . يرفضهvalidation ( وده يخلّي التلوين مستحيل، فالزم الـ `...]` 

في البحث، لكن لو في شك هتتطلبوا تشرحوا وتدافعواAI tools  مسموح تستخدموا **:Academic integrity** .عن الشغل. كل واحد يكتب كوده ويقدر يشرحه سطر بسطر. وممنوع النسخ من اإلنترنت أو من زميل 

### **وإيه اللي مطلوب نبنيهWorkflow  الـ1.5** 



<!-- Start of picture text -->
1.Input 2. Graph model 3. Choose algorithm 4. Solver 5. Results<br>vertices + edges adjacency list + parameters BT/GA/MA colours + metrics<br>Generators: Random graph / Presets (Petersen, Cycle, Complete) Visualization (coloured graph) + Convergence plot<br>Import from file (.txt/ .csv edge list) + Comparison table (k, time, steps)<br><!-- End of picture text -->

output  للـinput  — رحلة البيانات من الـFigure 2 

.( / ملفrandom / preset  )أوvertices + edges  المستخدم يدخل **:Input** .1 .validation  بعد `Graph` object (adjacency list)  يتحوّل لـinput  الـ **:Graph model** .2 .«Compare all»  أوMA  أوGA  أو **algorithm + parameters:** BT **اختيار الـ** .3 . `Result` (colouring, k, conflicts, time, history, log)  بيشتغل وبيرجّع **:Solver** .4 .log +  جدول مقارنة+ convergence plot +  باأللوانgraph  رسم الـ **:Output** .5 

**( النهائيةDeliverables) اللي مطلوب نسلّمه** 

|**التفاصيل**|**Deliverable**|
|---|---|
|. وتعليمات تشغيلREADME مشروع منظّم )البنية تحت(، يشتغل بأمر واحد، فيه<br>b|Python code .1|
|.algorithm، parameters، visualisation، metrics ، اختيارgraph إدخال|(UI) . التطبيق2|



8 / 37  •  Graph Colouring Problem Solver — Team Guide 

.parameters  وتأثير الـalgorithms 3 جداول ورسومات تقارن الـ Experiments .3 Project idea (2) Main functionalities (3) Similar (1) : أقسام إجبارية7 Report .4 applications (4) Literature review: 4–6 papers (5) Dataset (6) Algorithms + (Documentation) .. والزم يوضّح دور كل عضوexperiments results (7) Development platform 5 . أسئلة لكل عضو على المشروع كله+  حيdemo Discussion .5 



<!-- Start of picture text -->
Graph, generators, parsers Result, Params, conflicts, validate time, k, stats, tables<br><!-- End of picture text -->

: الملفات ومين مسؤول عن كل واحدFigure 3 — Architecture 

```
graph-colouring-solver/
├── app.py                  # M5  Streamlit UI
├── graph_model.py          # M1  Graph, generators, parsers (txt/csv/DIMACS)
├── common.py               # M1  Result, GAParams, conflicts, validate
├── backtracking.py         # M2
├── ga_operators.py         # M3  selection, crossover, mutation (shared with MA)
├── ga.py                   # M3
├── local_search.py         # M4
├── ma.py                   # M4
├── metrics.py              # M6
├── benchmark.py            # M6  runs experiments -> results/*.csv + plots
├── tests/                  # M6 (+ every member adds tests for own module)
├── data/                   # presets + DIMACS .col files
├── results/                # CSVs and figures for the report
├── requirements.txt  README.md
└── report/                 # drafts of the report sections
```

**(Definition of Done) امتى نقول المشروع »خلص«؟** بيشغّل أي واحد فيهم أوUI  الـpresets. (2)  على كل الـcolouring valid  بيطلّعواalgorithms ( التالت1) passing. (5)  كلهاtests ( الـ4) . بتظهرplots  والـmetrics  الـcrash. (3) « من غيرCompare all» . كل عضو قادر يشرح المشروع كلهreport. (6) التجارب اتعملت والنتايج في الـ 

9 / 37  •  Graph Colouring Problem Solver — Team Guide 

## **6 الجزء التاني: توزيع المهام بالعدل على الـ أعضاء** 

### **workload  مبادئ التوزيع والـ2.1** 

- papers 6–4)  واحد يقراه ويلخّصهreport + paper  جزء من الـ+ **كامل بتاعهmodule كل عضو عنده** 

   - .( لكل واحدpaper  فبقى6 مطلوبين، وإحنا 

- ، في اليوم األول `Interface Contract` (2.2)  بنتفق على الـ **:مفيش حد مستني التاني بدون ما يشتغل** . للي محتاجه من التانيmock/stub فكل واحد يبدأ بـ 

- عندهM5  ومسؤول عن الدمج؛Team Lead  لكنهalgorithms  عنده شغل أخف في الـM1 **:الحِمل متوازن** .metrics + tests + experiments  عندهM6 ؛evolutionary part  عندهم الـM4  وM3  تقيل؛UI .(integration tests  ينسّق ويعملM6) arty **بتاعهmodule  لـtests كل واحد مسؤول عن** 



<!-- Start of picture text -->
M1 Graph Model (+ Team Lead)<br>Graphfobject<br>em M3 GeneticAlgorithm |——> M4 Memetic Algorithm<br>Result object (common contract: coloring, k, time, history ...)<br>M6 Metrics + Tests<br>+ Experiments<br><!-- End of picture text -->

— مين بيدّي إيه لمينFigure 4 

|**)اقتراحPaper الـ**<br>**(للبحث**|**Report أجزاء الـ**|**ساعات**<br>***تقريبية**|**الملفات**|**الدور**|**العضو**|
|---|---|---|---|---|---|
|Applications /|Project idea، (1)|28|graph_model.py,|Team Lead +|M1|
|survey of graph|(7) Platform، Roles||common.py,|Graph Model &||
|colouring|||README|I/O||



10 / 37  •  Graph Colouring Problem Solver — Team Guide 

|Exact /<br>constructive<br>methods (DSATUR,<br>Welsh–Powell)|Backtracking (6)<br>details|26|backtracking.py|Backtracking|M2|
|---|---|---|---|---|---|
|GA for graph<br>colouring|GA details (6)|28|ga.py,<br>ga_operators.py|Genetic<br>Algorithm|M3|
|Memetic / hybrid|MA + (6)|28|local_search.py,|Memetic|M4|
|evolutionary<br>algorithms for GCP|parameter tuning||ma.py|Algorithm +<br>Tuning||
|Graph visualisation|Main (2)|30|app.py|UI +|M5|
|/ solver tools|functionalities +<br>screenshots|||Visualisation||
|Benchmarking /|Similar apps، (3)|30|metrics.py,|Metrics, Tests,|M6|
|DIMACS challenge|(5) Dataset، (6)||benchmark.py,|Experiments,||
||، تجميع الـResults<br>report||/tests|Report<br>integration||



papers  ساعات لكل واحد(. اتأكدوا من عناوين الـ8–6  )حواليreport share  والـtests * تقديرات تقريبية بتشمل كتابة الكود والـ Galinier & Hao "Hybrid evolutionary algorithms for graph : قبل لستشهاد )أمثلة للبحثGoogle Scholar بنفسكم من **ا** Lewis "A Guide to ، وكتابcoloring"، Brélaz "New methods to color the vertices of a graph"، Welsh & Powell 1967 

.("Graph Colouring 

### **( )يتتفق عليه في اليوم األولInterface Contract  الـ2.2** 

، ساعة24  في أولrepo  ويرفعه على الـ `common.py` يكتبه فيparallel. M1 ده أهم جزء عشان الشغل يبقى 

.والباقي يلتزموا بيه حرفيًا 

```
from dataclasses import dataclass, field
from typing import Dict, List, Optional
Colouring = Dict[str, int]          # {"A": 1, "B": 2, ...}  colour = 0..k-1
@dataclass
class GAParams:                      # used by GA and MA (MA adds the last two)
    pop_size: int = 50
    generations: int = 200
    crossover_rate: float = 0.8
    mutation_rate: float = 0.05      # per-gene probability
    elite_count: int = 2
    selection: str = "tournament"    # "tournament" | "roulette"
    tournament_size: int = 3
    patience: int = 50               # stop if no improvement
    seed: Optional[int] = None
    ls_iterations: int = 20          # MA only: local-search intensity
    ls_rate: float = 1.0             # MA only: fraction of children improved
```

```
@dataclass
```

11 / 37  •  Graph Colouring Problem Solver — Team Guide 

```
class Result:
    algorithm: str                   # "Backtracking" | "GA" | "MA"
    success: bool                    # valid colouring found?
    colouring: Optional[Colouring]   # None if failed
    k_used: Optional[int]            # number of colours in the solution
    conflicts: int                   # 0 if valid
    time_ms: float
    iterations: int                  # BT: steps | GA/MA: generations
    backtracks: int = 0              # BT only
    history: List[int] = field(default_factory=list)  # best conflicts per generation
    log: List[str] = field(default_factory=list)      # human-readable trace
    timed_out: bool = False
# Graph (M1)
#   g = Graph.from_edges(["A","B","C"], [("A","B"),("B","C")])
#   g.vertices -> list[str]        g.adj -> dict[str,set[str]]     g.edges -> list[tuple]
#   g.degree(v)  g.count_conflicts(colouring)  g.is_valid(colouring)
# Solvers (M2, M3, M4) - same style everywhere
def solve_backtracking(g, timeout_s: float = 10.0) -> Result: ...
def solve_ga(g, params: GAParams) -> Result: ...      # loops over k internally
def solve_ma(g, params: GAParams) -> Result: ...      # loops over k internally
```

**Contract قواعد الـ** األلوان أرقام منstrings. (3)  أسماءvertices ( الـ2) . بدون إعالم الكلsignature ( مفيش حد يغيّر الـ1) الزم تتحسب بـ `conflicts` ( الـ5) .(success=False)  حتى لو فشل `Result` الزم يرجّعsolver ( أي4) .0 الزم تتحكم فيهاrandomness ( أي6) . عشان الكل يقيس بنفس المسطرةM1  بتاعة `g.count_conflicts` . `seed` بـ 

**كارت كل عضو2.3** 

**Team Lead + Graph Model & I/O M1** 

بتاعك، فإنت أول حد الزم يسلّم )حتى لو نسخةGraph  أساس المشروع كله. كل الباقيين بيستخدموا الـ **:الدور** . والدمجrepo مبدئية في أول يومين(. وإنت كمان مسؤول عن الـ **(Tasks) المهام** .1 )اتجاهين، يرفض **class Graph:** `vertices` , `adj` (dict of sets), `edges` , `add_vertex` , `add_edge` . `degree` , `neighbors` , `copy` ،(duplicates ، يتجاهلself-loop .2 )ومنها الكل بيقيس `is_valid(colouring)` و `count_conflicts(colouring)` **:الدوال المشتركة** .(صح `p` )سطورDIMACS `.col` ، وملفedge `A B` )، CSV (u,v)  أو سطر لكل `A-B, A-C` )  نص **:Parsers** .3 .( `e u v` و `edge n m` .، صيغة غلطself-loop ، مش معرّفvertex ، فاضيgraph **: رسائل خطأ واضحة+ Validation** .4 

.، صيغة غلطself-loop ، مش معرّفvertex ، فاضيgraph **: رسائل خطأ واضحة+ Validation** 

12 / 37  •  Graph Colouring Problem Solver — Team Guide 

vertices، Petersen (χ=3)، 7 : مثال الـpresets  وـ **Generators:** `random_graph(n, p, seed)` .5 Cycle C5 (χ=3)، Complete K5 (χ=5)، Bipartite K3,3 (χ=2)، Grötzsch/Mycielski (11 .vertices، χ=4) 

`clique_lower_bound(g)` بسيط( وgreedy  أوWelsh–Powell) **Bounds:** `greedy_upper_bound(g)` .6 .k-loop  هيستخدموهم في الـM2/M3/M4 .( بسيط يكفيtriangle )ولو ،PRs  والـbranches ، قواعد الـ `requirements.txt` ، README ، والبنيةrepo  إنشاء الـ **:Team lead** .7 . `run_demo.py` اجتماع أسبوعي ومحاضر مختصرة، الدمج النهائي وسكريبت . جدول أدوار األعضاء+ Development platform (7)  القسم+ Project idea (1)  القسم **:Report** .8 

**المعرفة المطلوبة** ، قراءة كود زمايلكgraphs، Git workflow  بسيط، أساسياتregex وPython OOP، sets/dicts، parsing .PRs في الـ 

**خطوات التنفيذ** . يرجّع بيانات صحrepo + folders + `common.py` (Result, GAParams) + Graph stub :1 اليوم .1 .count_conflicts/is_valid + tests +  كاملGraph :2 اليوم .2 .parsers + validation + generators + presets + bounds :1 األسبوع .3 .merge conflicts، integration ، حل الـPRs : مراجعة3–2 األسبوع .4 .submission ، تجهيز الـREADME ، تجميع الـ `run_demo.py` :4 األسبوع .5 

**Deliverables** 

والـGraph  للـ `graph_model.py` ، `common.py` ، `data/presets` ، `requirements.txt` ، README، tests .، محاضر لجتماعاتreport ( من الـ7)( و1) ، األقسامparsers **ا** 

**Dependencies** 

**بيدّي لـ محتاج من** Graph + Result + conflicts + bounds • :الكل PRs  • الكل: مراجعة الـtests : تعليقات على الـM6 للـUI • M6: presets  للـM5: parsers/generators benchmark 

**Checklist** 

.branches  وعارف الـaccess  متعمل والكل عندهrepo الـ ☐ . ساعة وكل األعضاء قرأوه24  اترفع خالل `common.py` ☐ .duplicates  والـself-loop  بيضيف لتجاهين وبيرفض **ا** `Graph.add_edge` ☐ .(invalid وvalid)  أمثلة على األقل5  متجرّبين على `is_valid` و `count_conflicts` ☐ 

13 / 37  •  Graph Colouring Problem Solver — Team Guide 

. صح، وبيرمي رسائل خطأ مفهومةDIMACS  وملفCSV  بيقرا النص والـparser الـ ☐ . لكل واحد وموثّق في ملفχ  كلها موجودة ومعروفpresets الـ ☐ .seed  مع نفس الـgraph  بيدّي نفس الـ `random_graph` ☐ .presets ( على كل الـlower ≤ χ ≤ upper)  شغالينbounds الـ ☐ . يتكسرmain  اتراجعت واتدمجت من غير ما الـPRs كل الـ ☐ .( اتكتبوا وجدول األدوار كامل7)( و1) القسمين ☐ **خلصت امتى؟** من غيرpreset  أوinput  ويشتغل على أي `from graph_model import Graph` لما أي عضو يقدر يعمل .passing  بتاعتكtests ما يسألك، والـ 

**Backtracking Search M2** ، فصحتك أهم منMA  وGA  اللي بيتقارن بيهاground truth  الدقيق. نتايجك هي الـalgorithm  الـ **:الدور** .سرعتك **المهام** .1 والـsteps  ألوان بالظبط ويرجّع الحل أو فشل مع عدد الـk : يحاول يلوّن بـ `backtrack_k(g, k)` .backtracks k ، وأولupper bound  لحد الـlower bound  من الـk : يجرّب `solve_backtracking(g, timeout_s)` .2 .χ ينجح هو :(. اختياريsimulation  األعلى األول )ده اللي استخدمناه في الـdegree  الـ **:Vertex ordering** .3 .DSATUR .4 يستخدم لون جديد واحد بس زيادة علىvertex ، وأي0  دايمًا لونvertex  أول **:Symmetry breaking** .(اللي اتستخدم قبله )بيقلل البحث جدًا `assign C=0` / `reject E=0` /  بنصوص زيlist، وbacktracks وsteps  عدّاد **:Counters + log** .5 .UI  للـ `backtrack A` .6 مع أحسن حل لقيته )أو `timed_out=True` ، ولو عدّى الحد يرجّعN node  متابعة الوقت كل **:Timeout** .(فشل واضح .trace  مثال+ report: pseudocode + complexity أ( من الـ-6) القسم .7 **المعرفة المطلوبة** ، وإزاي الـ `O(k`<sup>`n`</sup> `)` بشكل مبسّط، التعقيدpruning، `constraint satisfaction` ، الـRecursion، DFS .backtracks  بيقلل الـordering 

14 / 37  •  Graph Colouring Problem Solver — Team Guide 

##### **خطوات التنفيذ** 

.( )مفيش جار بنفس اللون `is_safe(v, c)` اكتب .1 .C4 وK3 , …( وجرّبها علىv0, v1)  بترتيب ثابتrecursion اكتب الـ .2 .presets (Petersen=3، K5=5، K3,3=2، Grötzsch=4)  للـχ  وتأكد منk-loop لفّها في .3 .log وcounters ضيف .4 . قبل/بعدsteps  وقارن عدد الـdegree  بالـordering ضيف .5 . مبتتغيّرشχ  وتأكد إنsymmetry breaking ضيف .6 .M6  معbenchmark ، ثمtests . ثمtimeout ضيف .7 

**Deliverables** 

أ( من-6)  قبل/بعد التحسينات«، القسمsteps» ، جدول `backtracking.py` ، `tests/test_backtracking.py` 

. واحدpaper ، ملخصreport الـ 

**Dependencies** 

|**بيدّي لـ**|**محتاج من**|
|---|---|
|tests  الحقيقي للـUI • M6: χ  للـM5: Result + log|M1:<br>`Graph` ,<br>`Result` ,<br>`count_conflicts` ,|
|للمقارنةχ : قيمة الـbenchmark • M3/M4 والـ|bounds|



##### **Checklist** 

.( واحدvertex  منgraph ، من غير جيرانvertex)  متجرّبة بحلت حدّية **ا** `is_safe` ☐ .( أو فشل صحيح `g.is_valid` )متأكد بـvalid  بترجّع حل `backtrack_k` ☐ .presets  صح على كل الـχ ☐ 

. لوحدهvertex ، فاضيedges (χ=1)، graph  من غيرgraph :الحلت الخاصة **ا** ☐ 

. بيطلع نصوص مقروءةlog  بيتحسبوا والـbacktracks  والـsteps الـ ☐ 

. كبير حقيقيgraph  شغال ومجرّب بـtimeout الـ ☐ 

.( اتقاسوا )جدول قبل/بعدsymmetry breaking  والـordering الـ ☐ .contract  متملّي بكل الحقول حسب الـ `Result` الـ ☐ .simulation  من الـtrace  ومثالpseudocode أ( مكتوب بـ-6) القسم ☐ .vertices 4  منgraph  لـsearch tree أقدر أشرح الكود سطر بسطر وأرسم ☐ 

15 / 37  •  Graph Colouring Problem Solver — Team Guide 

**خلصت امتى؟** 

قدر يعتمد علىM6 من التعليق، وUI  بيحمي الـtimeout  المعروف، والـχ  تديكpresets لما كل الـ .ground truth نتايجك كـ 

**Genetic Algorithm M3** functions ، فاكتبها كـMA  في الـimport  بتاعتك هتتعمل لهاoperators  ومكوّناته. الـGA  بناء الـ **:الدور** .مستقلة وواضحة **المهام** .1 )ترتيب ثابت للـvertices  من األلوان بطول عدد الـ **Representation:** chromosome = list .(vertices 

.( )قيم موجبةroulette  بتاعة الـselection ، وتتأكد إنها بتشتغل مع **Fitness:** `1/(1+conflicts)` .2 .( لتنويع الجودةgreedy  منseeded : عشوائي )اختياري **:Initial population** .3 .(parameter  )اختيار بـroulette  و **Selection:** tournament .4 .crossover_rate ( بـuniform : )اختياري **Crossover:** one-point .5 .6 علىsmart mutation : )اختياريk-1..0  لون عشوائي منmutation_rate  بـ **Mutation:** per-gene .( فقطconflicts  اللي عليهاvertices الـ .patience  أوmax generations  أو **Elitism + main loop + stopping:** conflicts=0 .7 .(convergence plot  )للـgeneration  في كلconflicts  تسجيل أحسن **:History** .8 . `solve_ga(g, params)` (k-loop)  و `solve_ga_fixed_k(g, k, params)` .9 .report ب( من الـ-6) القسم .10 

**المعرفة المطلوبة** ، وفهم الفرق بينnotebook (components + `run_ga` )، section 8 (pitfalls)  من الـ4 و3 وSections 2 .exploitation  وexploration 

**خطوات التنفيذ** . في المحاضرة وأعد كتابتها لمشكلتنا `run_ga` )مش الكود( من انسخ **الفكرة** .1 .( بنقطة قطع ثابتةcrossover : واختبره لوحده )مثال `ga_operators.py` فيoperator اكتب كل .2 . معروف إنه ينفعk  صغير بـgraph  وجرّبها على `solve_ga_fixed_k` اكتب .3 .stopping criteria وhistory ضيف .4 .M1  بتاعةbounds  باستخدامk-loop ضيف الـ .5 .1  وارفعها قبل نهاية األسبوع3  في اليومfunctions  على أسماء الـM4 اتفق مع .6 

16 / 37  •  Graph Colouring Problem Solver — Team Guide 

. بيدّي نتايج متكررةseed ( وتأكد إنM4  مختلفة )بالتنسيق معparameters جرّب .7 

**Deliverables** 

ثابت، األلوان في المدى(، بياناتchromosome  )طول الـoperators  للـ `ga_operators.py` ، `ga.py` ، tests 

.paper ب(، ملخص-6) ، القسمconvergence الـ 

##### **Dependencies** 

|**بيدّي لـ**|**محتاج من**|
|---|---|
|M5: Result + •**(! )حرِجoperators : الـM4**|M1:<br>`Graph` ,<br>`count_conflicts` , bounds,|
|للمقارنةmetrics • M2: χ  للـhistory • M6: Result<br>()بيستلم منه|`GAParams`|



##### **Checklist** 

.(gene/allele/population : متوثّق )اللي في المحاضرةchromosome encoding الـ ☐ 

.conflicts=0  بس لما1.0  بترجّعfitness الـ ☐ 

. متساويةfitness  متجرّبة ومش بترجّع خطأ لما كل الـselection (tournament/roulette) الـ ☐ 

.(k-1..0)  بيحافظ على الطول والمدىcrossover الـ ☐ 

.(test)  بيغيّر كل الجيناتrate=1 ما بيغيّرش حاجة، وmutation rate=0 الـ ☐ 

. مبينزلش من جيل للتانيfitness  شغال: أحسنelitism الـ ☐ 

.(k=3  معk=3، Petersen  معCycle C5)  صغيرةpresets  بيحلGA الـ ☐ 

. بتتسجّل ومظبوطة الطولhistory الـ ☐ . متكررةseed نتايج بنفس الـ ☐ . وهو اشتغل بيها من غير تعديلM4  اتسلّمت لـoperators الـ ☐ 

.(3.5  باألرقام )زيmutation وcrossover أقدر أشرح مثال ☐ 

**خلصت امتى؟** 

run، وM4  بتاعتك بيستخدمهاoperators ، والـpresets  على الـvalid colouring  يطلّع `solve_ga` لما 

. يدّي نفس النتيجةseed بنفس الـ 

#### **Memetic Algorithm + Parameter Tuning M4** 

وGA  والمقارنة بينparameters ، وتعمل الدراسة العلمية بتاعة الـM3  بتاعGA  فوق الـMA  بناء الـ **:الدور** 

.MA 

17 / 37  •  Graph Colouring Problem Solver — Team Guide 

**المهام** 

.1، جرّب كل األلوان وانقله للون اللي بيدّيconflict  عليهvertex  لكل **:Local search (hill-climbing)** ties . أضف عشوائية في اختيار الترتيب أو الـ `ls_iterations` ؛ كرر لحد مفيش تحسن أوconflicts أقل .عشان تتجنب الدوران في نفس المكان .( `ls_rate` على األبناء قبل ما يدخلوا الجيل الجديد )بنسبةlocal search  استدعاء+ GA  نفس حلقة **:MA** .2 . `ga_operators.py` منimport ؛ اعملoperators  للـ **مفيش نسخ** .M3  بنفس شكل `solve_ma` (k-loop)  و `solve_ma_fixed_k` .3 **Parameter tuning study:** population size، mutation rate، crossover rate، .4 runs 10  بتغيّره لوحده وبتثبّت الباقي، ومتوسطparameter  — كلls_iterations، selection method . مختلفةseeds بـ .generation  أغلى لكلMA ( مقابل الوقت، ولماذاconflicts وk)  الجودة **:GA vs MA مقارنة** .5 .(M5  )بتديها لـsliders  وحدود الـUI  قيم افتراضية مناسبة تتحط في الـ **:defaults توصية الـ** .6 .report ج( من الـ-6) القسم .7 

**المعرفة المطلوبة** 

، من ملف المشروعmeme (Dawkins) ، فكرة الـlocal maxima (section 1.3) وHill-climbing .seeds ، وتصميم تجارب بـ8.4 وexploration/exploitation (2.3)، pitfalls 8.3 

**خطوات التنفيذ** .1 بتقلconflicts  وتأكد إن الـconflicts  فيهchromosome  واختبره لوحده: خد `local_search.py` اكتب .وال بتزيد أبدًا 

.(stubs  واستخدم3  )أو اتفق على األسماء في اليومM3  بتاعةoperators استنى .2 .seed  ونفس الـgraph  على نفس الـGA  وقارن مع `ma.py` اكتب .3 .parameter ( لكلM6  بتاع `benchmark.py` اكتب سكريبت تجارب بسيط )أو استخدم .4 .5؟ إيه أحسن قيمة؟ ليه؟trend حلّل النتايج: إيه الـ .report  وحط النتايج في الـM5  لـdefaults سلّم الـ .6 

**Deliverables** 

-6) ، القسمdefaults ، توصية الـtuning (CSV + PNG) ، جداول ورسومات الـ `local_search.py` ، `ma.py` .paper ج(، ملخص 

**Dependencies** 

**بيدّي لـ محتاج من** :sliders • M6  للـM5: Result + defaults + ranges M1: Graph/conflicts • **( )حرِجoperators : الـM3** report  للـtuning نتايج المقارنة والـ : أدوات تشغيل التجارب• M6 

18 / 37  •  Graph Colouring Problem Solver — Team Guide 

##### **Checklist** 

.( عشوائيchromosome 100  علىtest)  أبدًاconflicts  مابيزوّدش الـlocal search الـ ☐ 

.GA  ومفيش كود متكرر منoperators  للـimport  بيعملMA الـ ☐ . شغالين ومؤثرين `ls_rate` و `ls_iterations` الـ ☐ . على األقلGA  بنفس صحة الـpresets  بيحلMA الـ ☐ .params  والـseeds  بنفس الـMA  وGA مقارنة ☐ .CSV ، والنتايج متسجلةruns 10 ×  قيمtuning: 5 parameters × 3–4 تجارب الـ ☐ . فيها محاور وعناوين واضحةplots الـ ☐ 

.M5  الموصى بيها اتسلّمت لـdefaults الـ ☐ 

ج( فيه تحليل )مش جداول بس(: إيه التفسير؟-6) القسم ☐ . بتساعدpopulation  لوحده بيتعلق، وليه الـlocal search أقدر أشرح ليه ☐ 

**خلصت امتى؟** 

مكتوبة ومفسّرة، وأقدر أجاوب »إيه الفرق الحقيقي بينtuning ، ونتايج الـUI  بيشتغل من خالل الـMA لما .« في مشروعنا؟MA  وGA 

**UI + Visualisation M5** 

. الوش اللي الدكتور هيشوفه. التطبيق الزم يبقى بسيط وواضح ويشتغل من غير ما يكسر **:الدور** 

**المهام** .. يتحسم في اليوم األول مع الفريقTkinter  )مقترح( أو **framework:** Streamlit **قرار الـ** .1 random graph (n, p, seed)، dropdown ، زرارedges  والـvertices  للـ **Input panel:** text area .2 .(txt/csv/col) ، رفع ملفpresets للـ . **Algorithm selector:** Backtracking / GA / MA / Compare all .3 **Parameter widgets:** pop size، generations، crossover، mutation، elitism، selection، .4 . — مع قيم افتراضية وحدود منطقيةtournament size، ls_iterations، timeout BT ،legend ،(seed  ثابت بـnetworkx + matplotlib، layout)  باأللوانgraph  رسم الـ **:Visualisation** .5 .valid  باألحمر لو الحل مشconflict edges وإبراز الـ / (bar chart +  )جدولComparison / (algorithm  )خط لكل **Tabs:** Visualization / Convergence .6 .(BT  بتاعtrace) Log 

.7 كبير علىgraph  للمستخدم بشكل مفهوم؛ وتنبيه لو الـM1  عرض رسائل **:Error handling** 

.Backtracking 

19 / 37  •  Graph Colouring Problem Solver — Team Guide 

.CSV  تحميل الصورة والنتايج **:Export** .8 .report + screenshots  في الـMain functionalities (2) القسم .9 

**المعرفة المطلوبة** 

Result ، الـStreamlit (widgets، `session_state` ، tabs، columns)، `nx.draw_networkx` ، matplotlib .( )تدفق واضح، رسائل خطأ، قيم افتراضيةUX ، وأساسياتcontract 

**خطوات التنفيذ** 

.، فمتستناش حدcontract  وهمي بنفس الـResult  يرجّع **mock solver** كامل بـUI : اعمل1 األسبوع .1 .parsers( وM1)  الحقيقيGraph اربط الـ .2 .(MA  ثمGA  ثمBT)  الحقيقية واحد ورا التانيsolvers اربط .3 . على شكل الجدولM6  بلتفاق معcomparison tabs  والـconvergence ضيف الـ **ا** .4 .responsiveness (spinner/progress)  الكبيرة وراجع الـgraphs جرّب حلت الخطأ والـ **ا** .5 .demo script (3.9)  وجهّزreport  نهائية للـscreenshots خد .6 

**Deliverables** 

(، ملخص2) ، تعليمات تشغيل )سطر واحد(، القسمscreenshots ،( )وملفات مساعدة لو احتجت `app.py` 

.paper 

**Dependencies** 

|**بيدّي لـ**|**محتاج من**|
|---|---|
|bugs • : تغذية راجعة عن الـM6 • الكل: واجهة التشغيل|M1: Graph + parsers + presets • M2/M3/M4:|
|README  للـM1: screenshots|: دوال جداولranges • M6 وsolvers • M4: defaults<br>المقارنة|



**Checklist** 

.1  من األسبوعmock solver  شغالة بالـUI الـ ☐ 

.، والملف كلهم شغالينpresets ، الـrandom اإلدخال اليدوي، الـ ☐ .crash  غلط بيظهر برسالة واضحة من غيرinput أي ☐ .«Compare all»  بيشتغل لكل واحد ولـalgorithm اختيار الـ ☐ 

.( )مجرّب إن تغييرها بيغيّر النتيجةsolver  بتتبعت فعليًا للـparameters كل الـ ☐ .( )فحص يدوي `colouring` المرسوم بيبيّن األلوان صح ومتساوي معgraph الـ ☐ .valid  بتظهر باألحمر لما الحل مشconflict edges الـ ☐ .labels  فيهاplots  األربعة شغالة والـtabs الـ ☐ 

. مبتتعلقشUI ، والـtimeout وspinner  كبير: فيgraph الـ ☐ 

20 / 37  •  Graph Colouring Problem Solver — Team Guide 

. شغالexport PNG/CSV الـ ☐ 

. جاهزينdemo script وscreenshots ☐ 

**خلصت امتى؟** 

. ويفهم النتيجة من غير ما تشرحلهRun ، يضغطgraph لما حد من برا الفريق يفتح التطبيق، يدخل 

**Metrics, Testing, Experiments & Report Integration M6** 

. النهائي بشكل موحّدreport  بتثبت إن الشغل صح وبتقيس جودته. وإنت مسؤول عن تجميع الـ **:الدور** 

**المهام** 

.1: تقيس الوقت بـ **metrics.py:** `run_with_metrics(solver, graph, params, runs)` لنحراف المعياري على، والمتوسط و **ا** `time.perf_counter` ، k، conflicts، iterations، success rate .seeds عدة 

(؟algorithm، k، conflicts، time، iterations، optimal) DataFrame  دالة تبني **:جدول المقارنة** .2 .M5 يستخدمه 

.3 عشوائية بأحجامgraphs) benchmark suite  علىalgorithms  يشغّل التالت **:benchmark.py** .plots وCSV  لو اتحمّل( ويطلّعpresets + DIMACS + مختلفة .4 أوvalid  بيرجّعsolver ، كلpresets  المعروف للـ **Tests (pytest):** Graph validation، χ لتseed  معdeterminism ، الـconflicts  وفيهsuccess  بصدق، مفيش حد بيدّعيsuccess=False **ا** ، ح 

.حدّية 

.Result  نصي لـinput  كامل منpipeline  تشغيل **:Integration tests** .5 .( ومتابعة اإلصالحاتGitHub Issues  أوrepo  )جدول في الـ **بسيطBug tracker** .6 .7(، وتجميع كل6)  فيexperiments ، نتايج الـ **Report:** (3) Similar applications، (5) Dataset .slides األقسام وتوحيد التنسيق والمراجع، والـ 

**المعرفة المطلوبة** 

، وإزاي تصمّمDIMACS ، صيغةpandas، pytest، matplotlib ،(mean/std) قياس الوقت صح، إحصاء بسيط .(budget  ونفس الـseeds  ونفس الـgraphs تجربة عادلة )نفس الـ 

**خطوات التنفيذ** . وهميsolver  واختبرها على `metrics.py` : اكتب1 األسبوع .1 .benchmark suite ، وجهّزM1  بالتعاون معGraph  للـtests : اكتب2–1 األسبوع .2 k  بيقولGA ً الحقيقية أول ما تتسلّم، وراجع الشذوذ )مثالsolvers  علىbenchmark : شغّل3–2 األسبوع .3 .(bug =  الحقيقيχ أقل من 

21 / 37  •  Graph Colouring Problem Solver — Team Guide 

.report ، ورسومات للـM4 : تجارب المقارنة مع3 األسبوع .4 .( )ملحق بchecklist ، ومراجعة نهائية بالـslides  والـreport : تجميع الـ4 األسبوع .5 

**Deliverables** 

،(6) ( ونتايج5)( و3) ، األقسامplots، bug list و `metrics.py` ، `benchmark.py` ، `tests/` ، `results/*.csv` .paper ، ملخصslides  المدمج والـreport الـ 

**Dependencies** 

**بيدّي لـ محتاج من** : بيانات التجارب • الكل: تقريرM4 • : جدول المقارنةM5 M2 +) M1: Graph/presets • M2/M3/M4: solvers النهائيreport  • الفريق: الـbugs الـ report ( • الكل: نصوص الـground truth للـ **Checklist** .seeds  وبتتكرر على عدة `perf_counter` بتقيس الوقت بـmetrics الـ ☐ .UI  ربطه بالـM5جدول المقارنة شغال و ☐ .( ومتوثّقpresets ، متحدد )أحجام، كثافةbenchmark suite الـ ☐ .(report  مكتوب في الـtests  )وعدد الـtests passing كل الـ ☐ . المعروفχ  أقل منk  بيطلعsolver اتأكدت إن مفيش ☐ .(graphs/seeds  عادل )نفس الـbudget  اتشغلت بـexperiments الـ ☐ . وبتتولّد بأمر واحد `results/` محفوظة فيplots  والـCSVs الـ ☐ في `nx.coloring.greedy_color` ً تطبيقات على األقل )مثال3  فيهSimilar Applications قسم ☐ أونالين( مع الفرق بينهم وبينvisualisation ، وأدواتSageMath  فيNetworkX، `chromatic_number` .مشروعنا 

**Checklist** 

. المستخدمةbenchmark graphs  وإيهtraining dataset  بيشرح ليه مفيشDataset قسم ☐ 

. المدمج موحّد التنسيق وفيه المراجع وجدول أدوار األعضاءreport الـ ☐ 

. النهائية )ملحق ب( اتمّت بالكاملchecklist الـ ☐ 

**خلصت امتى؟** 

متراجع منreport ، والـtests passing  تقدر تعيد توليده بأمر واحد، وكل الـreport لما أي رقم في الـ 

.كل األعضاء 

22 / 37  •  Graph Colouring Problem Solver — Team Guide 

**Report  ملكية أجزاء الـ2.4** 

|**مساعدة من**|**المسؤول**<br>**الرئيسي**|**القسم المطلوب في التعليمات**|**#**|
|---|---|---|---|
|الكل يراجع|M1|Project idea in detail|1|
|M1 (input), M6 (metrics)|M5|Main functionalities|2|
|M5|M6|Similar applications in the market|3|
|يوحّد الصياغةM6|paper كل واحد|Literature review (4–6 papers)|4|
|M1 (generators, DIMACS<br>parser)|M6|Dataset employed|5|
|، بتاعهalgorithm كل واحد يكتب<br>يوحّد النتايجM6و|M3<br>M2<br>M6<br>+<br>M4|Algorithms + experiments results|6|
|M5 (UI libs)|M1|Development platform|7|
|كل عضو يراجع وصف دوره|M1|(دور كل عضو )إجباري|—|



### **: كل واحد يفهم المشروع كلهCross-training 2.5** 

**ليه ده مهم؟** مناقشة األعضاء، وكل األعضاء الزم يساهموا في كل المراحل. لو حد+ report  الـ+ code التقييم على الـ .مبيفهمش غير جزئه، الدرجة هتتأثر 

**قواعد بسيطة** 

PR . كل واحد يراجع **Pair review:** M1↔M5 (Graph/UI)، M2↔M6 (BT/tests)، M3↔M4 (GA/MA) 

.لزميله والزم يفهمه قبل ما يوافق 

graph  بتاعه للفريق علىmodule  كل أسبوع واحد مختلف يشرح **:( دقيقة15)  أسبوعيWalkthrough** .صغير بالورقة 

. مرة على األقل في كل أسبوعrepo  على جهازه من الـ **الكل يشغّل التطبيق كامل** . قبل التسليم كل واحد يجاوب على األسئلة دي من غير ما يبص في الورقة **:Mock viva** 

|**اإلجابة المختصرة**|**#السؤال**|
|---|---|
|valid. NP-hard أقل عدد ألوان لتلوين|1 وليه المشكلة صعبة؟chromatic number إيه الـ|
|.فمفيش حل سريع مضمون للكل||
|.vertex  = لونn، gene  بطولlist|2؟chromosome  بتاع الـrepresentation إيه الـ|



23 / 37  •  Graph Colouring Problem Solver — Team Guide 

|l  i  maximisation  لـminimisation تحويل<br>.مع حماية من القسمة على صفر|(؟conflicts+1)/1  وليهfitness إيه الـ|3l  i|
|---|---|---|
|. على كل ابنMA = GA + local search|؟MA  عنGA فرق|4|
|.conflict ترك الفرع أول ما يحصل|؟Backtracking  فيpruning إيه الـl|5    l|
|ّ . في أسوأ حالة<br>`k`<sup>`n`</sup>الفضاء|بيبطّأ؟Backtracking ليه|6 ّ|
|تصاعديًا ونوقف أول ماk نجرّب<br>.conflicts=0|؟GA  بالـχ إزاي بنالقي|7    ا|
|population ،الجينات المفقودة مبترجعش<br>.(premature convergence) بتتجمّد|؟mutation rate=0 إيه تأثير|8|
|ا أ  graph  هوinput . الـlearning أل، مفيش<br>.instance (3.1)|؟ وال أل؟dataset ليه محتاجين     أ|9 ا أ       أ|
|M1  من<br>`g.is_valid(colouring)`<br>.algorithms لكل الـ|؟valid إزاي بنتأكد إن الحل|10|
|.أحسن أفراد بيعدّوا للجيل الجاي زي ما هم|؟elitism إيه الـ  ّ|11    ّ|
|ونفسseeds  ونفس الـgraphs نفس الـ<br>.runs ، ومتوسط على عدةbudget الـ|بعدل؟algorithms إزاي قارنتوا بين الـ|12|



### **وطريقة الشغلTimeline  الـ2.6** 



<!-- Start of picture text -->
Week 1 Week 2 Week 3 Week 4<br><!-- End of picture text -->

(Week 12/13  عن ميعاد التسليم بالظبط فيTA  أسابيع )اضغطوها لو الوقت أقل؛ اسألوا الـ4  — خطةFigure 5 

|**Milestone**|**الهدف**|**الفترة**|
|---|---|---|
|`common.py`+ Graph stub|.UI  الـframework وcontract الكل يقرأ الدليل ويتفق على الـ|2–1 اليوم|
|repo على الـ|||



24 / 37  •  Graph Colouring Problem Solver — Team Guide 

|أ        أ operators • UI  يرفع الـM3<br>mock شغالة بـ|أ.(mocks  بتاعه )معmodule كل واحد يبني الهيكل األساسي لـ|1 األسبوع        أ|
|---|---|---|
|أ     UI  شغالين من الـBT + GA|أ.UI  الحقيقية تتربط بالـalgorithms الـ|2 األسبوع|
|CSVs • « شغالCompare all»<br>أولية|أ.MA + integration + experiments + tuning|3 األسبوع|
|أ       ناجح لكل األعضاءMock viva|أ.Report + slides + rehearsal + submission   أ|4 األسبوع         أ|



##### **طريقة الشغل** 

، وواحد على األقلPull Request ، صغيرة `m1-graph` , `m2-bt` , …)، commits)  لكل عضو **Git:** branch . دايمًا شغال `main` يراجع قبل الدمج. الـ دقيقة(: إيه خلص؟ إيه اللي معطّلني؟ إيه اللي محتاجه من مين؟20)  في األسبوع2 **:اجتماعات** . ينسّقM1  فورًا؛group  ابعت للـ **مشكلة بتعطّل غيرك؟** . في نفس اليوم `common.py` تحديث+  = رسالة للكلcontract  أي تعديل في الـ **:اختبر بسرعة** 

25 / 37  •  Graph Colouring Problem Solver — Team Guide 

## **Complete Project :الجزء التالت Simulation** 

**ده؟Simulation إزاي اتعمل الـ** steps،)  اللي تحت، فكل األرقامgraph  وشغّلته فعليًا على الـalgorithms 3  صغير للـreference كتبت كود GA/MA . األوقات هتختلف على جهازكم، والـ (، األوقاتbacktracks، conflicts، generations **حقيقية** تاني. ده مثال توضيحي مش كودseed  اللي بيالقي الحل عنده ممكن يتغيّر معgeneration فيهم عشوائية فالـ .؛ المطلوب منكم تكتبوا الكود بتاعكمsubmission الـ **؟Dataset  هل المشروع محتاج3.1** 

**.Machine Learning  بالمعنى بتاع الـdataset اإلجابة القصيرة: أل، مش محتاجين** 

بيتدرّبmodel : مفيش `learning problem` مش `search / optimisation problem` ألن المشروع ده **ليه؟** بتاعهinput ، والـ  بيتطوّر علىGA . الـtraining/testing split على بيانات ومفيش **مشكلة واحدة في كل مرة** .graph « نفسه = الـproblem instance هو »الـ 

|**الستخدام**|**graph مصدر الـ**|
|---|---|
|.(<br>`User-Defined Graphs` ) ده المتطلب األساسي في ملف المشروع|**( المستخدم يدخّله بإيده1**|
|ثابت؛ ده األساس لتجاربseed  وedge = p  واحتمالvertices n  بعددgraph نولّد<br>.scalability األداء والـ|**Random generator (2**<br>`G(n, p)`|
|.testing: Cycle C5 (χ=3)، Petersen (3)، K5 (5)، K3,3 (2)، Grötzsch (4) للـ|**ليهاχ  معروفPresets (3**|
|Dataset employed (preferably publicly»  بتطلبreport تعليمات الـ|**عامBenchmark (4**|
|`DIMACS Graph Colouring`«. المرجع المعروف لمشكلتنا هوavailable)|**)اختياري ومفضّل للـ**|
|χ( واسمها و<br>`myciel3` ,<br>`myciel4` ,<br>`queen5_5`زي<br>`.col`)ملفات<br>`instances`<br>DIMACS graph coloring» المعروف ليها متاحة على صفحة المسابقة. ابحثوا عن|**(report**|
|المنشورة قبل ما تكتبوها في الـχ «، ونزّلوا الملفات بنفسكم وتأكدوا منinstances<br>.report||



لكل `e u v` ، وبعده سطرedges  والـvertices  بيحدد عدد الـ `p edge N M` بسيطة: سطرDIMACS صيغة ملف . بتاعهاparser  يكتب الـM1 .(1  )األرقام بتبدأ منedge 

؛ استخدمناoptimisation  ألن المشكلةtraining dataset  اكتبوا بوضوح »ال يوجد **:(5  )القسمreport في الـ** «. ده بيردDIMACS  منbenchmark graphs ( معروف )جχ  بـpresets ( مثبتة )بseeds  مولّدة بـgraphs ()أ . مش محتاجينهdataset  من غير ما نختلقdataset على سؤال الـ 

26 / 37  •  Graph Colouring Problem Solver — Team Guide 

**مواد7  السيناريو: جدول امتحانات3.2** 

بحيثtime slots  لو في طالب مسجّل فيهم لتنين. عايزين أقل عدد من الـedge  مواد. بين مادتين7 كلية عندها **ا** .مفيش طالب عنده امتحانين في نفس الوقت 

|**ا Degree**|**( اب مشتركين**|**الجيران )طال**|**المادة ا**|**Vertex ا**|
|---|---|---|---|---|
|3||B, C, D|AI|A|
|3||A, C, E|Databases|B|
|4||A, B, D, E|Operating Systems|C|
|3||A, C, F|Networks|D|
|4||B, C, F, G|Algorithms|E|
|3||D, E, G|Statistics|F|
|2||E, F|Compilers|G|



.( صحadjacency list  )للتأكد إن الـdegrees = 22 = 2 × 11 edges مجموع الـ 

### **اللي بيحصل جوه السيستم خطوة بخطوة3.3** 

**graph : المستخدم يدخّل الـ1 الخطوة** 

```
Vertices:  A, B, C, D, E, F, G
Edges:     A-B, A-C, A-D, B-C, B-E, C-D, C-E, D-F, E-F, E-G, F-G
Algorithm: [x] Compare all        GA/MA: pop=30, generations=100, crossover=0.8,
                                         mutation=0.05, elitism=2, tournament(3), seed=42
```

**Graph (M1)  بناء الـ+ Parsing + Validation :2 الخطوة** 

.vertices  طرفيه موجودين في الـedge تقسيم النص، حذف المسافات، التأكد إن كل 

«(، ومفيشSelf-loops make colouring impossible»  يترفض برسالة `C-C` ً )مثالself-loop فحص: مفيش 

.(edge  نفس الـ `B-A` وduplicate ( `A-B` .degrees  )الجدول فوق( وحساب الـadjacency list بناء الـ 

.5 و3  بينχ . يعنيupper bound = Δ+1 = 5 ،(A-B-C triangle  )ألن **Bounds:** lower bound = 3 

**( بيشتغل )ملخص قبل التفاصيلalgorithm : كل3 الخطوة** 

|**اللي بيعمله على المثال**|**Algorithm**|
|---|---|
|من غيرstep 15)  ينجحk=3 ،(backtracks 6 وstep 14)  فيفشلk=2 ، فيفشلk=1 يجرّب<br>.(backtracks|Backtracking              ّ|



27 / 37  •  Graph Colouring Problem Solver — Team Guide 

GA عندvalid : الحلk=3 .(ً )مستحيل فعالgeneration 100  بعدconflicts 3 : أحسن حل فيهk=2 .generation 4 .generation 0  من الـvalid  بيصلّح األفراد فيتالقى حلlocal search : الـk=3 .: نفس الفشلk=2 MA 

### **الحقيقيtrace : الـBacktracking 3.4** 

بدرجةA,B,D,F ، وبعدهمdegree=4  عندهمE وC) . **C, E, A, B, D, F, G** :( )األعلى األولdegree الترتيب بالـ (.G ، ثم3 

**( مينفعشk=2  )بيفشل ويثبت إنk = 2 (أ** 

```
assign C=0
reject E=0        (E neighbour of C)
assign E=1
reject A=0        (neighbour of C)
assign A=1
reject B=0        (neighbour of C)
reject B=1        (neighbour of A and E)      --> B has no colour: DEAD END
backtrack A       (A has no other colour)
backtrack E       (E has no other colour)
backtrack C
assign C=1        (try the other colour for C)
assign E=0
assign A=0
reject B=0 ; reject B=1   --> DEAD END again
backtrack A ; reject A=1 ; backtrack E ; reject E=1 ; backtrack C
--> all options for C exhausted  => k=2 impossible
Total: 14 colour attempts, 6 backtracks
```

،« مش بس بيقول »مينفعشbacktracking  ألوان. الـ3 ( فمحتاجينtriangle)  متوصلين ببعضC وB وA **:تفسير** 

.لت ده كمان **ا** لحتم **ا** بعد ما يستنفد كل **بيثبتها** 

**( )بينجحk = 3 (ب** 

|**الشرح**||**Action**|**#**<br>|
|---|---|---|---|
||.0  في الترتيب ياخد اللونvertex أول|`assign`|1<br>`C=0`|
||.0  ولونهC  جار لـE|`reject`|2<br>`E=0`|
||. متاح1 اللون|`assign`|3<br>`E=1`|
||.C  جار لـA|`reject`|4<br>`A=0`|
||. مسموح1 ، فاللونE  مش جار لـA|`assign`|5<br>`A=1`|
||.C  جار لـB|`reject`|6<br>`B=0`|
||.(1  )لونهمE وA  جار لـB|`reject`|7<br>`B=1`|



28 / 37  •  Graph Colouring Problem Solver — Team Guide 

|. متاح2 اللون|`assign B=2`|8|
|---|---|---|
|.C  جار لـD|`reject D=0`|9|
|.A  جار لـD|`reject D=1`|10|
|. ينفع2  فاللونA=1, C=0  جيرانهD|`assign D=2`|11|
|. ينفع0  فاللونD=2, E=1 جيرانه|`assign F=0`|12|
|.(0  )لونهF  جار لـG|`reject G=0`|13|
|.(1  )لونهE  جار لـG|`reject G=1`|14|
|**.backtracks 0 :خلص**. ينفع2  فاللونE=1 وF=0|`assign G=2`|15|



.C=0, E=1, A=1, B=2, D=2, F=0, G=2 → **χ = 3 :النتيجة** 

**M2 تحسين لـ** k=2 (14 وk=1 (2 steps)  بتوعstep 16 ، هيوفر الـ1  بدلlower bound (3)  من الـk-loop لو بدأ الـ كبيرةgraphs . وعلىk=1..3  لـbacktracks 7 وreference code: 31 step . اإلجمالي في الـsteps) .التوفير ده بيبقى ضخم 

### **k = 3 : خطوة بخطوة علىGA 3.5** 

**Fitness  وEncoding (أ** 

initial population:  عشوائي في الـindividual . نفترضgenes: `[A,B,C,D,E,F,G]` ترتيب الـ . `[2,0,0,2,1,0,0]` 

|**F-G**|**E-G**|**E-F**|**D-F**|**C-E**|**C-D**|**B-E**|**B-C**|**A-D**|**A-C**|**A-B**|**Edge**|
|---|---|---|---|---|---|---|---|---|---|---|---|
|0,0|1,0|1,0|2,0|0,1|0,2|0,1|0,0|2,2|2,0|أ2,0|األلوان|
|**✗**|✓|✓|✓|✓|✓|✓|**✗**|**✗**|✓|✓|؟Conflict|



. `fitness = 1/(1+3) = 0.25` ⇒ (F-G وB-C وA-D) conflicts = 3 الـ 

**(3 ، نقطة القطع بعد الجينone-point) Crossover (ب** 

|**Conflicts**|**Chromosome**|||
|---|---|---|---|
|3||`[2,0,0 | 2,1,0,0]`|Parent 1|
|2||`[1,2,0 | 0,1,0,2]`|Parent 2|
|3||`[2,0,0,0,1,0,2]`|Child 1 = P1[:3] +|
||||P2[3:]|



29 / 37  •  Graph Colouring Problem Solver — Team Guide 

|( فقطF-G)**1**|`[1,2,0,2,1,0,0]`|Child 2 = P2[:3] +|
|---|---|---|
|||P1[3:]|



#### **Mutation (ج** 

⇒ 1  لـ0  منD  الـgene  غيّرتmutation . الـChild 1 = `[2,0,0,0,1,0,2]` (3 conflicts) لستكشافmutation  بس(. الـB-C)  واحدconflict  فيها **ا** ممكن تحسّن وممكن تضر؛ ده `[2,0,0,1,1,0,2]` .العشوائي 

**(seed=42 ، )حقيقيpopulation د( تطوّر الـ** 

|**النتيجة**|**k**<br>**generation  في كلconflicts أحسن**|
|---|---|
|k=3 ( ⇒ جرّبtriangle فشل )مستحيل لوجود|2<br>**conflicts 3**أحسن حل فيهgeneration 100 بعد   ّ|
|generation 4 نجح عند|3<br>Gen0: 2 → Gen1: 2 → Gen2: 1 → Gen3: 1 →**Gen4: 0**|



run  في الـ18.75 ms = (k=3 +  الفاشلk=2) . الوقت الكلي `A=1, B=2, C=0, D=2, E=1, F=0, G=2` :الحل 

.ده 

### **Local Search : الفرق الوحيد هو الـMA 3.6** 

individual . مثال على الـhill-climbing  )في البداية وكل ابن جديد( بيعدّي علىindividual ، بس كلGA نفس الـ : `[2,0,0,2,1,0,0]` (3 conflicts) بتاعنا 

|**Conflicts**<br>**بعدها**|**ليه؟**|**الحركة**|**vertex الـ**|**الخطوة**|
|---|---|---|---|---|
|ا      2|مفيش عليه وال جار1 : اللونB=0, C=0, D=2 جيرانه|1 → 2   ا|A|1|
|ا      1|مفيش عليه وال جار2 : اللونA=1, C=0, E=1 جيرانه|2 → 0   ا|B|2|
|**0**|مفيش عليه وال جار2 : اللونE=1, F=0 جيرانه|2 → 0   ا|G|3|



MA  واحدة. ولذلك على المثال ده الـlocal search  من جولة **valid colouring** وده `[1,2,0,2,1,0,2]` :النتيجة 

بياخدindividual  ألن كلGA  )أكبر منms 43.96  وبوقتgeneration 0 (history = [0]) لقى الحل في الـ 

.(local search 

**ملحوظة** 

.(3.7)  األكبرgraphs  كاملة؛ الفرق الحقيقي بيظهر في الـMA المثال صغير جدًا فمش هيبيّن مميزات الـ 

30 / 37  •  Graph Colouring Problem Solver — Team Guide 

**Performance Comparison 3.7** 

#### **مواد7 أ( على مثال الـ** 

|**مضمون**<br>**األمثل؟**|**Steps / Generations**|**Time**<br>**(ms)**|**Conflicts**|**Colours**<br>**(k)**|**Algorithm**|
|---|---|---|---|---|---|
|(نعم )باإلثبات|31 steps, 7 backtracks|0.12|0|3|Backtracking|
||(k=1..3)|||||
|لا|generation 4 الحل عند|18.75|0|3|GA|
|لا|generation 0 الحل عند|43.96|0|3|MA|



)لونAI + Algorithms • **Slot 3** :(1  )لونOS + Statistics • **Slot 2** :(0  )لون **Slot 1** : الناتجschedule الـ .✓ edge  ليهمslot . بنراجع: وال مادتين في نفس الـDatabases + Networks + Compilers :(2 



<!-- Start of picture text -->
Input: graph (7 vertices, 11 edges) Output: valid colouring, k = 3<br>@) .<br>A<br>) (e) :<br>©) :<br>CS) S<br>C) ©) : F<br><!-- End of picture text -->

( ألوان )اليمين3  )اليسار( والحل بعد التلوين بـgraph  — الـFigure 6 

**( عشوائية أكبر )تجربة حقيقيةgraphs ب( على** 

seeds  بـk، mutation=0.05، 5 runs  لكلGA/MA: pop=50، 150 generations . ثابتةseeds  بـRandom graphs `G(n,p)` degree  )ترتيب بالـ  هناBacktracking  الفاشلة(. الـk  )والوقت الكلي بيشمل محاوالت2  بتبدأ منk-loop مختلفة، والـ **نسخة بسيطة** .(timeout  أوsymmetry breaking بس، من غير 

|**M**|**A**||**GA**|**Backtrac**|**king (exact**|**Graph**<br>**)**|
|---|---|---|---|---|---|---|
|**Time**|**k (5 runs)**|**Time**|**k (5 runs)**|**Time**|**Steps**|**χ**|
|150 ms|3 (5/5)|77 ms|3 (5/5)|0.1 ms|46|n=10, 13 edges<br>3|
|1,628 ms|5 (5/5)|532 ms|5–6 (avg 5.4)|4.5 ms|7,264|n=20, 70 edges<br>5|
|2,744 ms|5 (5/5)|1,137 ms|6–7 (avg 6.4)|29 ms|45,934|n=30, 134 edges<br>5|
|4,997 ms|5 (5/5)|2,092 ms|6–8 (avg 7.0)|4,287 ms|6,809,480|n=50, 231 edges<br>5|



31 / 37  •  Graph Colouring Problem Solver — Team Guide 



<!-- Start of picture text -->
Convergence on a 30-vertex graph, k = 5<br>17.5 —— GA<br>2 50 — MA (GA + hill-climbing)<br>o<br>= 12.5<br>°<br>2 10.0<br>&<br>=<br>§ 5.0<br>B25g 0.0 ene<br>(e) 10 20 30 40 50 60 70 80<br>Generation<br><!-- End of picture text -->

، تقريبًاconflicts 2~  بيفضل واقف عندGA) k=5  بـvertex 30  منgraph  علىruns 10 : متوسطFigure 7 — Convergence ( وصل لصفرMAو 

**إيه اللي بنتعلمه من األرقام دي؟** 

- 6,809,480 → 45,934 → 7,264 → 46 **: بيتضاعف بسرعةsteps  دقيق لكن عدد الـBacktracking** symmetry breaking،)  وتحسيناتtimeout  أكبر أو أكتر كثافة، الزمgraphs مع زيادة الحجم والكثافة. مع 

.(DSATUR 

أكبرk  )كان محتاج5  ألوان بينما األمثل8–6  طلّعn=50  وn=30  على **: أسرع لكن مش بيضمن األمثلGA** .(valid لحد ما القى حل 3–2  األربعة بتوع التجربة، لكن بوقت حواليgraphs  على الـ **runs ( في كل الـ5)  وصل لألمثلMA** .local search ، ألن كل ابن بيعملGA أضعاف الـ كـground truth، GA  للدقة على األحجام الصغيرة والـBT : بيكمّلوا بعض3  الـ **:report الستنتاج للـ** . لجودة أعلى لما نقبل وقت زيادةMA سريع، وbaseline 

**تنبيه علمي** 

benchmark أكتر وgraphs  الزم تكرروا علىreport (. في الـruns 5 وgraphs 4) دي تجربة صغيرة . واحدgraph ، وماتعمموش منstd  وmean  أو أكتر( وتحسبوا10)  أكترruns  وبـDIMACS 

### **( )تجربة حقيقية صغيرةParameter Tuning 3.8** 

**conflicts متوسط أقل** = . الرقمseeds 10 ، متوسطgenerations 60 ، ثابتvertex (134 edge)، k=5 30  عشوائيGraph 

.( )كل ما قلّ كان أحسن **generation في آخر** 

32 / 37  •  Graph Colouring Problem Solver — Team Guide 

|**Population**|**size (mutation**|**=0.05)**|**Muta**|**tion rate (pop=4**|**0)**|
|---|---|---|---|---|---|
|**MA**|**GA**|**pop**|**MA**|**GA**|**rate**|
|0.4|5.4|10|0.2|12.3|0.00|
|0.1|3.2|30|0.2|3.5|0.01|
|**0.0**|**1.8**|100|**0.0**|**2.1**|0.05|
||||0.0|7.9|0.20|



. بيخلط الجينات الموجودة بس ومفيشcrossover ( ألن الـconflicts 12.3)  بيقفGA  الـ **:Mutation=0** .(premature convergence)  في المحاضرةsection 8.3 حاجة جديدة بتدخل، وده نفس تحذير .(7.9)  بقى بيتصرف قريب من بحث عشوائيGA  بيبوّظ الحلول الكويسة، فالـ **:(0.2)  عاليMutation** .( لكن الوقت بيزيد تقريبًا بنفس النسبة1.8 → 5.4)  بيتحسّنGA  الـ ee **: أكبرPopulation** . . . بيعوّضlocal search  ألن الـ **parameters  أقل حساسية للـMA الـ** .defaults  متعددة قبل ما يوصي بالـgraphs  يكررها علىM4  واحد؛k واحد وgraph دي تجربة على 

### **شكل التطبيق النهائي3.9** 



<!-- Start of picture text -->
Graph Colouring Solver — BT / GA/ MA<br>1. Graph input emer | Games | Oy<br>ABwgrees:C0, ALC, AD,A A,C..EB-C, BE6 input 0p (vere, ages output vali aon, = 3<br>C:E, DoF, EF, EG, FG @)<br>=e ®<br>2. Algorithm @y<br>@ Backtracking @GA @MA Compare<br>s ©<br>3. GA/ MA Parameters ()<br>Population size: 30<br>CrossoverGenerations:rate:1000,80 (ey (F)<br>Mutation rate: 0.05<br>Eltism: 2 Selection: Tournament(3) Legend: HEED GEEED GEGED Status: vauio — 0 conmicts<br>bran ese: Performance Comparison<br>Algorithm Colours (k) Conflicts. Time (ms) Steps / Generations Optimal?<br>Backtracking 3 ° 0.12 31 steps, 7 backtracks _Yes (proved)<br>cA 3 ° 18.75 solved at gen 4 Found k=3<br>Ma 3 ° 43,96 solved at gen 0 Found k=3<br><!-- End of picture text -->

( اللي فوقSimulation  للتطبيق )األرقام اللي فيه من الـFigure 8 — Mockup 

|**المسؤول**|**اللي بيعمله**|**الجزء في الشاشة**|
|---|---|---|
|M5 + M1|+ edges + Random + Presets + Load file  والـvertices  للـtextarea<br>.رسائل خطأ|Graph Input .1|



33 / 37  •  Graph Colouring Problem Solver — Team Guide 

|M5|.«Compare all»  أوBT / GA / MA اختيار|Algorithm .2|
|---|---|---|
|M5 + M4|sliders: population, generations, crossover, mutation, elitism,<br>.MA  للـselection, + ls_iterations|Parameters .3|
|M5|/ عددVALID)  حالة الحل+ legend +  قبل وبعد التلوينgraph الـ<br>.(conflicts|Tab: Visualization|
|M5 +|. في نفس الرسمMA  وGA  لـgeneration  لكلconflicts|Tab: Convergence|
|M3/M4|||
|أM5 + M6|.bar chart + (?k, time, steps, optimal) جدول األداء|Tab: Comparison|
|M5 + M2|.Backtracking (assign / reject / backtrack)  بتاع الـtrace|Tab: Log|



**( تتعامل معاهاUI حالت الخطأ المتوقعة )الزم الـ** 

**رد السيستم اإلدخال** Self-loops make colouring impossible (C-C). Please remove» `C-C` «.it «.Vertex Z is not defined» vertices  مش فيZ  و `A-Z` «.Graph is empty: add at least one vertex» فاضيةvertices Backtracking timed out after N s. Showing the best» كبير بدون نتيجةgraph  علىBacktracking «.colouring found / try GA or MA timeout قبل الـ .error  لون واحد( من غيرvertices  )كل الـχ=1 edges  من غيرGraph **( دقايق3) discussion  للـDemo script** .«preset «Exam schedule (7 courses) افتح التطبيق، اختار .1 .bounds (3 ≤ χ ≤ 5)  والـadjacency وضّح الـ .2 .χ=3  والنتيجةLog (assign / reject / backtrack) : وريهم الـBacktracking شغّل .3 .convergence tab : وريهم الـMA وGA شغّل .4 . تاني: وريهم إنه بيقفGA  وشغّل0  لـmutation rate غيّر .5 . والوقتk «: وريهم الفرق فيCompare all»  وشغّلn=30  بـrandom graph اعمل .6 . وريهم رسالة الخطأ `C-C` حاول تدخل .7 .conclusion  واختم بالـCSV صدّر النتايج .8 

34 / 37  •  Graph Colouring Problem Solver — Team Guide 

## **مالحق** 

**( )هيكل بس، مش حل كاملSkeleton code :(ملحق )أ** 

.الهدف إنكم تبدأوا بسرعة بنفس األسماء. الجسم الفعلي الزم تكتبوه وتفهموه بنفسكم 

```
# ---- backtracking.py (M2) ----
def backtrack_k(g, k, order, stats, log):
    colouring = {}
    def safe(v, c):            # TODO: no neighbour already has colour c
        ...
    def solve(i):
        if i == len(order): return True
        v = order[i]
        for c in range(k):
            stats["steps"] += 1
            if safe(v, c):
                colouring[v] = c;  log.append(f"assign {v}={c}")
                if solve(i + 1): return True
                del colouring[v];  stats["backtracks"] += 1; log.append(f"backtrack {v}")
            else:
                log.append(f"reject {v}={c}")
        return False
    return colouring if solve(0) else None
# ---- ga.py (M3) ----
def fitness(chromosome, g, vertices):
    conflicts = g.count_conflicts(dict(zip(vertices, chromosome)))
    return 1.0 / (1.0 + conflicts)
def solve_ga_fixed_k(g, k, params):
    # 1) random population  2) loop generations: evaluate -> elitism -> select
    # 3) crossover -> mutate -> new population  4) stop if conflicts == 0 / patience
    ...
# ---- local_search.py (M4) ----
def local_search(chromosome, g, vertices, k, max_iter):
    # for each vertex with a conflict: move it to the colour with the fewest
    # conflicting neighbours; repeat until no improvement or max_iter.
    ...
```

35 / 37  •  Graph Colouring Problem Solver — Team Guide 

### **Final Submission Checklist :(ملحق )ب** 

##### **Report الـ** 

##### **الكود** 

.Project idea :1 القسم ☐ 

. جديد بأمر واحدclone التطبيق بيشتغل من ☐ 

Main functionalities + :2 القسم ☐ 

.screenshots 

.Similar applications :3 القسم ☐ 

.( لكل عضوpaper) papers 6–4 :4 القسم ☐ 

. كامل `requirements.txt` ☐ 

.tests passing كل الـ ☐ 

على كل الـvalid  بيرجّعواalgorithms 3 الـ ☐ .presets 

)وتوضيح إن المشكلةDataset :5 القسم ☐ 

.(optimisation 

.experiments  والـalgorithms : الـ6 القسم ☐ 

.Development platform :7 القسم ☐ 

.دور كل عضو واضح ☐ 

Design diagrams: architecture + workflow ☐ 

.algorithms  للـ+ flowchart 

.(المراجع مكتوبة صح، والصياغة بتاعتنا )مفيش نسخ ☐ 

##### **Discussion الـ** 

.مفيش مسارات ملفات مكتوبة على جهاز حد معيّن ☐ . بتتحكم في العشوائيةseeds الـ ☐ .الكود نضيف ومتعلّق عليه بشكل مفيد ☐ 

**التجارب** 

. متنوعةgraphs  علىalgorithms 3 مقارنة الـ ☐ 

parameters (mutation, population, تجارب الـ ☐ 



.run  على أكتر منstd وmean  بـresults الـ ☐ 

. فيها عناوين ومحاورplots الـ ☐ 

.(2.5)  سؤال12 كل عضو جاوب على الـ ☐ 

. مرة2  اتعمل بروفةdemo الـ ☐ 

.screen recording جهاز احتياطي أو ☐ 

### **سريعGlossary :(ملحق )ج** 

|**بالعربي المبسّط**|**English ّ**|
|---|---|
|نقطة / خط بين نقطتين|Vertex / Edge|
|تلوين مفيش فيه جارين بنفس اللون|Valid colouring|
|أقل عدد ألوان ينفع|Chromatic number|
|l طرفيه نفس اللونedge|Conflict|
|واحدvertex  / لونlist حل كامل مكتوب كـ|Chromosome / Gene|
|مجموعة الحلول / الجيل الحالي منها|Population / Generation|



36 / 37  •  Graph Colouring Problem Solver — Team Guide 

|(درجة جودة الحل )أعلى = أحسن|Fitness|
|---|---|
|اختيار اآلباء / خلط جينات أبّين / تغيير عشوائي صغير|Selection / Crossover /<br>Mutation|
|أحسن األفراد بيعدّوا للجيل الجاي زي ما هم|Elitism أ ّ|
|تحسين الحل بحركات صغيرة لحد ما مفيش تحسن|Local search / Hill-<br>climbing|
|قمة صغيرة مش هي أحسن حل|Local maximum|
|بتتشابه بدري وتقف عند حل مش كويسpopulation الـ|Premature convergence|
|الرجوع خطوة لما نتعطل / قطع فرع مفيش أمل فيه|Backtracking / Pruning|
|اإلجابة الصحيحة المعروفة اللي بنقيس عليها|Ground truthإ|
|قياسية بنختبر عليهاgraphs مجموعة|Benchmark|



— — نهاية الدليل 

37 / 37  •  Graph Colouring Problem Solver — Team Guide 

