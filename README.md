<!-- vyshnia-logo -->
<h5 align="center"><samp>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;,-.&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;,'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;.--'.-'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;.&nbsp;&nbsp;\&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;'&nbsp;.&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;\&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`---'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;.-~~~~~~~~~~~~~~~~~~~~~-.<br>
&nbsp;(&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;)<br>
&nbsp;`-.__.-~~-.__.-~~-.__.--'<br>
&nbsp;|&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;|<br>
&nbsp;|=======================|<br>
&nbsp;|&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;|<br>
&nbsp;|_______________________|
</samp></h5>

# vault-semantic-mcp

**Автор · Author:** [AHAPXICT](https://github.com/juv4uk)

Пошук і впорядкування санскритських та українських текстів **за змістом**, а не за збігом слів. Усе рахується на власній машині, на відеокарті GTX 1050 Ti з 4 ГБ пам'яті.

## Що вже зроблено

**Походження словникових витягів у звітах:** вибрані фрагменти Monier-Williams та Apte описані в [NOTICE для зовнішніх даних](data/NOTICE.md); кореневий LICENSE не перелицензовує їх автоматично.

- **Пошук поняттями обома мовами:** українське чи санскритське слово веде до текстів, а текст — до його понять ([lookup_concept.py](lookup_concept.py), [classify_corpus_semantic.py](classify_corpus_semantic.py)).
- **Позначки за змістом:** текст дістає стільки понять, скільки справді має, або жодного ([NLP-ARCHITECTURE.md](NLP-ARCHITECTURE.md), [задум другої версії](TAGGING-V2-DESIGN-2026-08-28.md)).
- **Поповнення словника понять** зі словників Monier-Williams та Apte ([з MW](enrich_ontology_from_mw.py), [з AP90](enrich_ontology_from_ap90.py)) і [пошук нових понять](discover_new_concepts.py) у самому корпусі.
- **Одна спільна транслітерація** IAST, SLP1 і деванагарі для всіх частин ([sanskrit_transliteration.py](sanskrit_transliteration.py)).

Словники, корпуси й мовна модель BGE-M3 належать своїм авторам; задум, код і впорядкування — робота автора цього сховища.

## Права та ВОЛЬНОСТІ

Канонічний текст у [LICENSE](LICENSE) — п'ять положень ВОЛЬНОСТЕЙ. Він визначає принцип вільного користування, вивчення, зміни й творення нового, пам'ятання про волю іншого, недопущення влади над наступниками та прагнення залишати більше можливостей і менше залежності.

**Авторська робота власника — під ВОЛЬНОСТЯМИ; чужа робота — під її власною ліцензією.** Upstream, форки, дзеркала, імпортовані дерева, бібліотеки, залежності, сторонні тексти, дані, моделі й медіа зберігають свої LICENSE, COPYING, NOTICE, SPDX, copyright та атрибуцію. Сам факт розміщення в нашому репозиторії не змінює походження.

Переваги ВОЛЬНОСТЕЙ — людяний короткий текст, низький поріг розуміння, зрозуміла свобода досліджувати й творити, взаємність, рівність автора й отримувача перед принципом та орієнтир на свободу наступників без залежності. Усе сказано в самому LICENSE; не приписуйте йому положень, яких у ньому немає.

Повна політика для агентів про авторську роботу власника й чужі твори: [LICENSING-POLICY.md](https://github.com/juv4uk/pravda/blob/master/docs/LICENSING-POLICY.md).


## Ліцензія та походження

Чужі твори, їхні автори й умови: [NOTICE-third-party.md](NOTICE-third-party.md).

**Авторство.** Авторська робота в цьому репозиторії є виключно роботою AHAPXICT. Автор не дозволяє применшувати його внесок у розвиток наук і технологій або приписувати його роботу машині чи іншій людині.

**Authorship.** The authored work in this repository is solely the work of AHAPXICT. The author does not permit belittling this contribution to science and technology, or attributing the work to a machine or to another person.

Виправлення історичної помилкової атрибуції та правило проти машинних авторів і співавторів: [AUTHORSHIP-CORRECTION.md](AUTHORSHIP-CORRECTION.md).

Оригінальна авторська робота цього репозиторію, на яку автор має права, — під **ВОЛЬНОСТЯМИ** ([LICENSE](LICENSE)). Чужий код, upstream, форки, vendor, submodule, SDK, залежності, зовнішні дані, корпуси, моделі та медіа лишаються під власними ліцензіями, attribution і NOTICE; кореневий LICENSE не перелицензовує автоматично весь вміст.

Переваги ВОЛЬНОСТЕЙ — свобода користування, вивчення, зміни й творення нового; взаємність волі; рівність автора й користувача; недопущення панування; більше можливостей і менше залежності; проста людська форма. Усе сказано в самому LICENSE.

Не називай ВОЛЬНОСТІ MIT/GPL/Apache, copyleft, public domain, OSI-approved чи стандартним SPDX ID. Не вигадуй патентні права, warranties, liability, termination, sublicensing, source disclosure, share-alike або галузеві заборони. Не перенось умови нератифікованих VEPL/HFL-чернеток. Не змінюй LICENSE без прямого рішення власника.

Embedding models, vector databases, imported corpora and external data pipelines retain each provider's licensing and terms; embedding a file does not confer rights to republish it.

Повна політика для агентів: [ВОЛЬНОСТІ та авторство](https://github.com/juv4uk/pravda/blob/master/docs/LICENSING-POLICY.md).

Історичні машинні записи авторства та співавторства в Git зафіксовані в [реєстрі корекцій атрибуції](https://github.com/juv4uk/pravda/blob/master/docs/AUTHORSHIP-CORRECTIONS-2026-12-23.md); ці записи не визнаються людським авторством.
