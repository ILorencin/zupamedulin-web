# Gradi en.html, it.html i de.html iz index.html (hrvatska stranica je izvor).
# Pokretanje iz glavne mape repozitorija:  python3 _alati/prijevodi.py
# Svaka zamjena mora pronaći svoj tekst; ako se index.html promijeni, skripta javlja
# koji tekst više ne postoji, pa se prijevod dopuni ovdje.
# Mape koje počinju s "_" GitHub Pages ne objavljuje.

import re
import sys
from pathlib import Path

KORIJEN = Path(__file__).resolve().parent.parent
IZVOR = (KORIJEN / "index.html").read_text(encoding="utf-8")

# ---------------------------------------------------------------- zajedničko

DANI = ["ponedjeljak", "utorak", "srijeda", "četvrtak", "petak", "subota", "nedjelja"]

JEZICI = {
    "en": {
        "locale": "en-GB",
        "dani": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "prosinac": "December",
        "datum": lambda dan, d, m, g: f"{dan}, {d} {m} {g}",
        "sat": lambda h: h,
        "sati": lambda a, b: f"{a} and {b}",
        "citanja_url": "https://www.vaticannews.va/en/word-of-the-day/{Y}/{M}/{D}.html",
        "casoslov_url": "https://universalis.com/",
    },
    "it": {
        "locale": "it-IT",
        "dani": ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"],
        "prosinac": "dicembre",
        "datum": lambda dan, d, m, g: f"{dan} {d} {m} {g}",
        "sat": lambda h: f"ore {h}",
        "sati": lambda a, b: f"ore {a} e {b}",
        "citanja_url": "https://www.vaticannews.va/it/vangelo-del-giorno-e-parola-del-giorno/{Y}/{M}/{D}.html",
        "casoslov_url": "https://hilp.hr/casoslov/danas/",
    },
    "de": {
        "locale": "de-DE",
        "dani": ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
        "prosinac": "Dezember",
        "datum": lambda dan, d, m, g: f"{dan}, {d}. {m} {g}",
        "sat": lambda h: f"{h} Uhr",
        "sati": lambda a, b: f"{a} und {b} Uhr",
        "citanja_url": "https://www.vaticannews.va/de/tagesevangelium-und-tagesliturgie/{Y}/{M}/{D}.html",
        "casoslov_url": "https://hilp.hr/casoslov/danas/",
    },
}

MJESECI = {
    "en": {11: "November", 12: "December", 1: "January"},
    "it": {11: "novembre", 12: "dicembre", 1: "gennaio"},
    "de": {11: "November", 12: "Dezember", 1: "Januar"},
}

# ---------------------------------------------------------------- tekstovi
# (hrvatski izvornik, en, it, de) – izvornik mora postojati u index.html

T = [
    # zaglavlje
    ('<html lang="hr">', '<html lang="en">', '<html lang="it">', '<html lang="de">'),
    ("<title>Župa Svete Agneze Medulin</title>",
     "<title>Parish of St Agnes, Medulin</title>",
     "<title>Parrocchia di Sant'Agnese, Medulin</title>",
     "<title>Pfarrei St. Agnes, Medulin</title>"),
    ('content="Župa Svete Agneze Medulin: raspored svetih misa, blagoslov obitelji, povijest župe, sveta Agneza i kontakt župnog ureda."',
     'content="Parish of St Agnes in Medulin, Istria: Mass times, blessing of families, parish history, St Agnes and parish office contact."',
     'content="Parrocchia di Sant\'Agnese a Medulin, Istria: orari delle Messe, benedizione delle famiglie, storia della parrocchia, Sant\'Agnese e contatti."',
     'content="Pfarrei St. Agnes in Medulin, Istrien: Gottesdienstzeiten, Segnung der Familien, Geschichte der Pfarrei, hl. Agnes und Kontakt."'),

    # navigacija
    ('aria-label="Glavna navigacija"', 'aria-label="Main navigation"', 'aria-label="Navigazione principale"', 'aria-label="Hauptnavigation"'),
    ('<a class="nav__ime" href="#">Sveta Agneza</a>', '<a class="nav__ime" href="#">St Agnes</a>',
     '<a class="nav__ime" href="#">Sant\'Agnese</a>', '<a class="nav__ime" href="#">St. Agnes</a>'),
    ('<li><a href="#mise">Mise</a></li>', '<li><a href="#mise">Masses</a></li>', '<li><a href="#mise">Messe</a></li>', '<li><a href="#mise">Gottesdienste</a></li>'),
    ('<li><a href="#o-zupi">O župi</a></li>', '<li><a href="#o-zupi">The parish</a></li>', '<li><a href="#o-zupi">La parrocchia</a></li>', '<li><a href="#o-zupi">Die Pfarrei</a></li>'),
    ('<li><a href="#sveta-agneza">Sveta Agneza</a></li>', '<li><a href="#sveta-agneza">St Agnes</a></li>', '<li><a href="#sveta-agneza">Sant\'Agnese</a></li>', '<li><a href="#sveta-agneza">Hl. Agnes</a></li>'),
    ('<li><a href="#citanja">Čitanja</a></li>', '<li><a href="#citanja">Readings</a></li>', '<li><a href="#citanja">Letture</a></li>', '<li><a href="#citanja">Lesungen</a></li>'),
    ('<li><a href="#ured">Župni ured</a></li>', '<li><a href="#ured">Parish office</a></li>', '<li><a href="#ured">Ufficio parrocchiale</a></li>', '<li><a href="#ured">Pfarrbüro</a></li>'),
    ('aria-label="Jezik"', 'aria-label="Language"', 'aria-label="Lingua"', 'aria-label="Sprache"'),

    # naslov
    ("<h1>Župa Svete Agneze</h1>", "<h1>Parish of St Agnes</h1>", "<h1>Parrocchia di Sant'Agnese</h1>", "<h1>Pfarrei St. Agnes</h1>"),

    # zornice
    ("<h2>Mise zornice</h2>", "<h2>Rorate Masses</h2>", "<h2>Messe dell'aurora</h2>", "<h2>Rorate-Messen</h2>"),
    ("""              U adventu slavimo zornice, rane jutarnje mise prije svitanja.
              Poslije svete mise družimo se uz čaj i kavu.""",
     """              During Advent we celebrate Rorate Masses, early morning Masses
              before dawn. After Mass you are welcome to stay for tea and coffee.""",
     """              In Avvento celebriamo le Messe dell'aurora (Rorate), all'alba,
              prima del sorgere del sole. Dopo la Messa ci ritroviamo per un tè o un caffè.""",
     """              Im Advent feiern wir Rorate-Messen, frühmorgens vor
              Sonnenaufgang. Nach der Messe gibt es Tee und Kaffee."""),
    ('<p class="zornica__zupa">Župa sv. Martina</p>', '<p class="zornica__zupa">Parish of St Martin</p>',
     '<p class="zornica__zupa">Parrocchia di San Martino</p>', '<p class="zornica__zupa">Pfarrei St. Martin</p>'),
    ('<p class="zornica__zupa">Župa sv. Agneze</p>', '<p class="zornica__zupa">Parish of St Agnes</p>',
     '<p class="zornica__zupa">Parrocchia di Sant\'Agnese</p>', '<p class="zornica__zupa">Pfarrei St. Agnes</p>'),
    ('<p class="zornica__datum">30.11. – 5.12.2026.</p>', '<p class="zornica__datum">30 November – 5 December 2026</p>',
     '<p class="zornica__datum">30 novembre – 5 dicembre 2026</p>', '<p class="zornica__datum">30. November – 5. Dezember 2026</p>'),
    ('<p class="zornica__datum">7.12. – 23.12.2026.</p>', '<p class="zornica__datum">7 – 23 December 2026</p>',
     '<p class="zornica__datum">7 – 23 dicembre 2026</p>', '<p class="zornica__datum">7. – 23. Dezember 2026</p>'),
    ("s početkom u 6:00 h", "starting at 6:00", "inizio alle ore 6:00", "Beginn um 6:00 Uhr"),
    ("<strong>Dođite, svi ste pozvani.</strong>", "<strong>Everyone is welcome.</strong>",
     "<strong>Venite, siete tutti invitati.</strong>", "<strong>Kommen Sie, alle sind herzlich eingeladen.</strong>"),
    ('alt="Plakat: Mise zornice. Ližnjan, župa sv. Martina, 30.11. – 5.12.2026.; Medulin, župa sv. Agneze, 7.12. – 23.12.2026., starting at 6:00."',
     None, None, None),  # alt se gradi niže, nakon zamjene sata

    # Božić
    ("<h2>Mise u božićno vrijeme</h2>", "<h2>Christmas Masses</h2>", "<h2>Messe nel tempo di Natale</h2>", "<h2>Gottesdienste in der Weihnachtszeit</h2>"),
    ("<p>Raspored svetih misa od Badnje večeri do Nove godine u župnoj crkvi svete Agneze.</p>",
     "<p>Masses from Christmas Eve to New Year's Day in the parish church of St Agnes.</p>",
     "<p>Le Sante Messe dalla Vigilia di Natale a Capodanno nella chiesa parrocchiale di Sant'Agnese.</p>",
     "<p>Heilige Messen von Heiligabend bis Neujahr in der Pfarrkirche St. Agnes.</p>"),
    ("<h3>Božićna ispovijed</h3>", "<h3>Christmas confessions</h3>", "<h3>Confessioni di Natale</h3>", "<h3>Beichtgelegenheit vor Weihnachten</h3>"),
    ("Badnjak, misa polnoćka", "Christmas Eve, Midnight Mass", "Vigilia di Natale, Messa della notte", "Heiliger Abend, Christmette"),
    ("Božić, Rođenje Gospodinovo", "Christmas Day, the Nativity of the Lord", "Natale del Signore", "Weihnachten, Geburt des Herrn"),
    ("Sveti Stjepan, prvomučenik", "St Stephen, the first martyr", "Santo Stefano, primo martire", "Hl. Stephanus, erster Märtyrer"),
    ('<p class="bozic__slavlje">Sveta Obitelj</p>', '<p class="bozic__slavlje">The Holy Family</p>',
     '<p class="bozic__slavlje">Santa Famiglia</p>', '<p class="bozic__slavlje">Fest der Heiligen Familie</p>'),
    ("Misa zahvalnica na kraju godine", "Thanksgiving Mass at the end of the year", "Messa di ringraziamento di fine anno", "Dankmesse zum Jahresschluss"),
    ("Nova godina, Sveta Marija Bogorodica", "New Year's Day, Mary, Mother of God", "Capodanno, Maria Santissima Madre di Dio", "Neujahr, Hochfest der Gottesmutter Maria"),

    # raspored
    ("<h2>Raspored</h2>", "<h2>Times</h2>", "<h2>Orari</h2>", "<h2>Termine</h2>"),
    ("<h3>Svete mise</h3>", "<h3>Holy Mass</h3>", "<h3>Sante Messe</h3>", "<h3>Heilige Messen</h3>"),
    ("<dt>Preko tjedna i subotom</dt>", "<dt>Weekdays and Saturdays</dt>", "<dt>Giorni feriali e sabato</dt>", "<dt>Werktags und samstags</dt>"),
    ("<dt>Nedjeljom</dt>", "<dt>Sundays</dt>", "<dt>Domenica</dt>", "<dt>Sonntags</dt>"),
    ("<dt>Molitva krunice</dt>", "<dt>Rosary</dt>", "<dt>Santo Rosario</dt>", "<dt>Rosenkranz</dt>"),
    ("<dd>svakodnevno prije svete mise</dd>", "<dd>daily before Mass</dd>", "<dd>ogni giorno prima della Messa</dd>", "<dd>täglich vor der Messe</dd>"),
    (">Detaljni tjedni raspored misa</a", ">Detailed weekly Mass schedule (in Croatian)</a",
     ">Orario settimanale dettagliato (in croato)</a", ">Ausführlicher Wochenplan (auf Kroatisch)</a"),

    # blagoslov obitelji
    ("<h3>Blagoslov obitelji</h3>", "<h3>Blessing of families</h3>", "<h3>Benedizione delle famiglie</h3>", "<h3>Segnung der Familien</h3>"),
    ("""                Želite li da župnik posjeti vaš dom i blagoslovi vašu obitelj,
                prijavite se putem kratkog obrasca.""",
     """                If you would like the parish priest to visit your home and bless
                your family, please sign up using the short form.""",
     """                Se desiderate che il parroco visiti la vostra casa e benedica la
                vostra famiglia, iscrivetevi tramite il breve modulo.""",
     """                Wenn Sie möchten, dass der Pfarrer Sie zu Hause besucht und Ihre
                Familie segnet, melden Sie sich bitte über das kurze Formular an."""),
    ("Obrazac ispunjavaju samo obitelji koje se do sada nisu prijavile.",
     "Only families who have not yet signed up need to fill in the form.",
     "Il modulo è solo per le famiglie che non si sono ancora iscritte.",
     "Das Formular ist nur für Familien, die sich noch nicht angemeldet haben."),
    (">Prijava za blagoslov obitelji</a", ">Sign up for a family blessing (form in Croatian)</a",
     ">Iscrizione alla benedizione (modulo in croato)</a", ">Anmeldung zur Segnung (Formular auf Kroatisch)</a"),
    ("<h3>Raspored blagoslova kuća u Medulinu</h3>", "<h3>House blessings in Medulin</h3>",
     "<h3>Benedizione delle case a Medulin</h3>", "<h3>Haussegnungen in Medulin</h3>"),
    ("<p>Župnik obilazi obitelji po područjima od 9. do 28. prosinca 2026.</p>",
     "<p>The parish priest visits families area by area from 9 to 28 December 2026.</p>",
     "<p>Il parroco visita le famiglie, zona per zona, dal 9 al 28 dicembre 2026.</p>",
     "<p>Der Pfarrer besucht die Familien nach Ortsteilen vom 9. bis 28. Dezember 2026.</p>"),

    # o župi
    ('alt="Pročelje župne crkve svete Agneze u Medulinu s dva zvonika"',
     'alt="Façade of the parish church of St Agnes in Medulin with its two bell towers"',
     'alt="Facciata della chiesa parrocchiale di Sant\'Agnese a Medulin con i due campanili"',
     'alt="Fassade der Pfarrkirche St. Agnes in Medulin mit den zwei Glockentürmen"'),
    ("<figcaption>Župna crkva svete Agneze, posvećena 1894.</figcaption>",
     "<figcaption>The parish church of St Agnes, consecrated in 1894</figcaption>",
     "<figcaption>La chiesa parrocchiale di Sant'Agnese, consacrata nel 1894</figcaption>",
     "<figcaption>Die Pfarrkirche St. Agnes, geweiht 1894</figcaption>"),
    ("<h2>O župi</h2>", "<h2>About the parish</h2>", "<h2>La parrocchia</h2>", "<h2>Über die Pfarrei</h2>"),
    ("<h3>Od Histra do glagoljaša</h3>", "<h3>From the Histri to the Glagolitic priests</h3>",
     "<h3>Dagli Istri ai sacerdoti glagolitici</h3>", "<h3>Von den Histrern zu den glagolitischen Priestern</h3>"),
    ("""              Medulinska prapovijest završava porazom Histra u naselju Mutila, a
              nastavlja se rimskom prisutnošću na antičkom kompleksu poluotočića
              Vižule i u uvali Burle. Ondje je od 1866. do 20. stoljeća pronađeno
              312 grobova s prilozima iz razdoblja od 1. do 6. stoljeća.""",
     """              Medulin's prehistory ends with the defeat of the Histri at the
              settlement of Mutila, and continues with the Roman presence at the
              ancient complex on the Vižula peninsula and in Burle bay. Between 1866
              and the 20th century, 312 graves were found there, with grave goods
              dating from the 1st to the 6th century.""",
     """              La preistoria di Medulin si chiude con la sconfitta degli Istri
              nell'abitato di Mutila e prosegue con la presenza romana nel complesso
              antico della penisola di Vižula e nella baia di Burle. Qui, dal 1866 al
              XX secolo, sono state rinvenute 312 tombe con corredi databili tra il
              I e il VI secolo.""",
     """              Die Vorgeschichte Medulins endet mit der Niederlage der Histrer in
              der Siedlung Mutila und setzt sich mit der römischen Präsenz in der
              antiken Anlage auf der Halbinsel Vižula und in der Bucht Burle fort.
              Dort wurden zwischen 1866 und dem 20. Jahrhundert 312 Gräber mit
              Beigaben aus dem 1. bis 6. Jahrhundert gefunden."""),
    ("""              Medulin je od srednjega vijeka glagoljaška župa, u kojoj se misa
              služila na staroslavenskom jeziku. Njezin je kaptol djelovao do 1564.
              Prethodna župna crkva, crkvica Majke Božje od Zdravlja iz 1697., stoji
              u središtu mjesta. U njoj je akademik Branko Fučić pronašao grafite
              iz 15. stoljeća pisane glagoljicom, bosančicom i latinicom.""",
     """              Since the Middle Ages Medulin has been a Glagolitic parish, where
              Mass was celebrated in Old Church Slavonic. Its chapter was active
              until 1564. The former parish church, the small church of Our Lady of
              Health from 1697, stands in the centre of the village. In it the
              academician Branko Fučić discovered 15th-century graffiti written in
              the Glagolitic, Bosnian Cyrillic and Latin scripts.""",
     """              Fin dal Medioevo Medulin è una parrocchia glagolitica, dove la Messa
              veniva celebrata in antico slavo ecclesiastico. Il suo capitolo rimase
              attivo fino al 1564. L'antica chiesa parrocchiale, la chiesetta della
              Madonna della Salute del 1697, si trova nel centro del paese. Al suo
              interno l'accademico Branko Fučić scoprì graffiti del XV secolo scritti
              in glagolitico, in cirillico bosniaco e in caratteri latini.""",
     """              Seit dem Mittelalter ist Medulin eine glagolitische Pfarrei, in der
              die Messe auf Altkirchenslawisch gefeiert wurde. Ihr Kapitel bestand
              bis 1564. Die frühere Pfarrkirche, das Kirchlein Maria Gesundheit aus
              dem Jahr 1697, steht im Ortszentrum. Darin entdeckte der Akademiker
              Branko Fučić Graffiti aus dem 15. Jahrhundert in glagolitischer,
              bosnisch-kyrillischer und lateinischer Schrift."""),
    ("<h3>Crkva svete Agneze</h3>", "<h3>The church of St Agnes</h3>", "<h3>La chiesa di Sant'Agnese</h3>", "<h3>Die Kirche St. Agnes</h3>"),
    ("""              Na mjestu današnje župne crkve nalazili su se groblje i crkva iz
              14. stoljeća. Novu crkvu, sagrađenu 1894. prema nacrtima Andjela
              Meyera, posvetio je biskup Ivan Flapp, a obnovljena je 1968.""",
     """              A cemetery and a 14th-century church once stood on the site of
              today's parish church. The new church, built in 1894 to plans by
              Andjelo Meyer, was consecrated by Bishop Ivan Flapp and restored in 1968.""",
     """              Sul luogo dell'attuale chiesa parrocchiale sorgevano un cimitero e
              una chiesa del XIV secolo. La nuova chiesa, costruita nel 1894 su
              progetto di Andjelo Meyer, fu consacrata dal vescovo Ivan Flapp e
              restaurata nel 1968.""",
     """              An der Stelle der heutigen Pfarrkirche befanden sich ein Friedhof
              und eine Kirche aus dem 14. Jahrhundert. Die neue Kirche, 1894 nach
              Plänen von Andjelo Meyer erbaut, wurde von Bischof Ivan Flapp geweiht
              und 1968 renoviert."""),
    ("""              Uz svetište se dižu dva zvonika visoka 33 metra. Crkva je isprva
              imala samo jedan, a drugi je 1908. podigao svećenik Luka Kirac,
              domoljub i istarski borac za hrvatski narod. Tako je medulinska crkva
              dobila sličnost sa zagrebačkom prvostolnicom i simbolički povezala
              Medulin s glavnim gradom Hrvatske. Zvonici s četiri zvona obnovljeni
              su 1981.""",
     """              Two bell towers, 33 metres high, rise beside the sanctuary. At first
              the church had only one; the second was built in 1908 by the priest
              Luka Kirac, a patriot and Istrian champion of the Croatian people. This
              gave the Medulin church a resemblance to Zagreb Cathedral, symbolically
              linking Medulin with the Croatian capital. The towers, with their four
              bells, were restored in 1981.""",
     """              Accanto al presbiterio si innalzano due campanili alti 33 metri. In
              origine la chiesa ne aveva uno solo; il secondo fu eretto nel 1908 dal
              sacerdote Luka Kirac, patriota e difensore istriano del popolo croato.
              Così la chiesa di Medulin assunse una somiglianza con la cattedrale di
              Zagabria, legando simbolicamente Medulin alla capitale croata. I
              campanili, con le loro quattro campane, furono restaurati nel 1981.""",
     """              Neben dem Altarraum erheben sich zwei 33 Meter hohe Glockentürme.
              Ursprünglich hatte die Kirche nur einen; den zweiten ließ 1908 der
              Priester Luka Kirac errichten, ein Patriot und istrischer Kämpfer für
              das kroatische Volk. So erhielt die Kirche von Medulin eine Ähnlichkeit
              mit der Kathedrale von Zagreb und verband Medulin symbolisch mit der
              kroatischen Hauptstadt. Die Türme mit ihren vier Glocken wurden 1981
              renoviert."""),
    ("""              Crkva je trobrodna, sa svetištem u polukružnoj apsidi, trostrukim
              ulazom i visokim pročeljem s prozorima. Srednju i bočne lađe
              osvjetljavaju prozori s lučnim završetkom, a lađe su međusobno
              odijeljene stupovima i lukovima.""",
     """              The church has three naves, a sanctuary in a semicircular apse, a
              triple entrance and a tall façade with windows. Round-arched windows
              light the central and side naves, which are separated by columns and
              arches.""",
     """              La chiesa è a tre navate, con il presbiterio nell'abside
              semicircolare, un triplice ingresso e un'alta facciata con finestre.
              Finestre ad arco a tutto sesto illuminano la navata centrale e quelle
              laterali, separate da colonne e archi.""",
     """              Die Kirche ist dreischiffig, mit dem Altarraum in einer
              halbrunden Apsis, einem dreifachen Eingang und einer hohen Fassade mit
              Fenstern. Rundbogenfenster erhellen das Mittel- und die Seitenschiffe,
              die durch Säulen und Bögen voneinander getrennt sind."""),
    ("<h3>Što se nalazi u crkvi</h3>", "<h3>Inside the church</h3>", "<h3>All'interno della chiesa</h3>", "<h3>In der Kirche</h3>"),
    ("""              U svetištu je kameni oltar, a iza njega mozaik Josipa Botterija iz
              1983. U crkvi su kipovi svete Agneze, Blažene Djevice Marije od
              Krunice, svetoga Jakova, Antuna i Petra te svete Male Terezije,
              škropionica iz stare župne crkve, križni put Marija Schergata i
              mramorna krstionica Ante Orlića.""",
     """              The sanctuary has a stone altar, with a 1983 mosaic by Josip
              Botteri behind it. The church also holds statues of St Agnes, Our
              Lady of the Rosary, St James, St Anthony and St Peter, and St Thérèse
              of Lisieux, a holy-water stoup from the old parish church, Stations of
              the Cross by Mario Schergat and a marble font by Ante Orlić.""",
     """              Nel presbiterio si trova l'altare in pietra e, dietro di esso, il
              mosaico di Josip Botteri del 1983. Nella chiesa ci sono le statue di
              Sant'Agnese, della Beata Vergine del Rosario, di San Giacomo, Sant'Antonio
              e San Pietro e di Santa Teresa di Lisieux, un'acquasantiera della
              vecchia chiesa parrocchiale, la Via Crucis di Mario Schergat e il fonte
              battesimale in marmo di Ante Orlić.""",
     """              Im Altarraum steht ein Steinaltar, dahinter ein Mosaik von Josip
              Botteri aus dem Jahr 1983. In der Kirche befinden sich Statuen der
              hl. Agnes, der Rosenkranzmadonna, der Heiligen Jakobus, Antonius und
              Petrus sowie der hl. Thérèse von Lisieux, ein Weihwasserbecken aus der
              alten Pfarrkirche, ein Kreuzweg von Mario Schergat und ein Taufbecken
              aus Marmor von Ante Orlić."""),
    ('<p class="tekst__izvor">Izvor: Glas Koncila</p>', '<p class="tekst__izvor">Source: Glas Koncila</p>',
     '<p class="tekst__izvor">Fonte: Glas Koncila</p>', '<p class="tekst__izvor">Quelle: Glas Koncila</p>'),

    # sveta Agneza
    ("<h2>Sveta Agneza</h2>", "<h2>St Agnes</h2>", "<h2>Sant'Agnese</h2>", "<h2>Die heilige Agnes</h2>"),
    ('<p class="agneza__blagdan">Zaštitnica župe, blagdan 21. siječnja</p>',
     '<p class="agneza__blagdan">Patron of the parish, feast day 21 January</p>',
     '<p class="agneza__blagdan">Patrona della parrocchia, festa il 21 gennaio</p>',
     '<p class="agneza__blagdan">Patronin der Pfarrei, Gedenktag am 21. Januar</p>'),
    ("<p>»Još nesposobna za kaznu, a već zrela za pobjedu.«</p>",
     "<p>“Too young to be punished, yet already ripe for victory.”</p>",
     "<p>«Non ancora idonea alla pena, ma già matura per la vittoria.»</p>",
     "<p>„Noch nicht alt genug für die Strafe, doch schon reif für den Sieg.“</p>"),
    ("<cite>sveti Ambrozije, milanski biskup</cite>", "<cite>St Ambrose, Bishop of Milan</cite>",
     "<cite>Sant'Ambrogio, vescovo di Milano</cite>", "<cite>Hl. Ambrosius, Bischof von Mailand</cite>"),
    ("""                U vrijeme progona cara Dioklecijana Agneza je odbila udaju za sina
                rimskog prefekta Sempronija. Kad se doznalo da je kršćanka,
                podvrgnuta je teškim poniženjima i mukama. O njezinoj muci i
                čudesima koja su je pratila postoje različite legende. Iako još
                djevojčica, do kraja je ostala hrabra: tješila je one koji su za
                njom žalili i bez straha pošla u smrt. Jedan joj je vojnik mačem
                odrubio glavu 21. siječnja, oko 304. godine. Pokopana je uz Via
                Nomentanu u Rimu.""",
     """                During the persecution under Emperor Diocletian, Agnes refused to
                marry the son of the Roman prefect Sempronius. When it became known
                that she was a Christian, she was subjected to cruel humiliation and
                torment. Various legends tell of her martyrdom and the miracles that
                accompanied it. Though still a girl, she stayed brave to the end:
                she comforted those who mourned her and went to her death without
                fear. A soldier beheaded her with a sword on 21 January, around the
                year 304. She was buried beside the Via Nomentana in Rome.""",
     """                Durante la persecuzione dell'imperatore Diocleziano, Agnese rifiutò
                di sposare il figlio del prefetto romano Sempronio. Quando si seppe
                che era cristiana, fu sottoposta a gravi umiliazioni e tormenti. Del
                suo martirio e dei miracoli che lo accompagnarono esistono diverse
                leggende. Pur essendo ancora una ragazza, rimase coraggiosa fino alla
                fine: consolava chi la piangeva e andò incontro alla morte senza
                paura. Un soldato la decapitò con la spada il 21 gennaio, intorno
                all'anno 304. Fu sepolta lungo la Via Nomentana a Roma.""",
     """                Während der Christenverfolgung unter Kaiser Diokletian weigerte sich
                Agnes, den Sohn des römischen Präfekten Sempronius zu heiraten. Als
                bekannt wurde, dass sie Christin war, wurde sie schweren Demütigungen
                und Qualen ausgesetzt. Über ihr Martyrium und die Wunder, die es
                begleiteten, gibt es verschiedene Legenden. Obwohl sie noch ein
                Mädchen war, blieb sie bis zuletzt tapfer: Sie tröstete jene, die um
                sie trauerten, und ging ohne Furcht in den Tod. Ein Soldat enthauptete
                sie am 21. Januar um das Jahr 304 mit dem Schwert. Sie wurde an der
                Via Nomentana in Rom begraben."""),
    ("""                Prema predaji, osam dana nakon smrti ukazala se roditeljima u
                zlatnoj haljini, s janjetom u ruci, i utješila ih slavom koju je
                zaslužila u nebu. Njezina mliječna sestra, sveta Emerencijana, kći
                Agnezine dadilje, kamenovana je nekoliko dana poslije, kad su je
                progonitelji zatekli u molitvi na Agnezinu grobu.""",
     """                According to tradition, eight days after her death she appeared to
                her parents in a golden robe, holding a lamb, and comforted them with
                the glory she had won in heaven. Her foster sister, St Emerentiana,
                the daughter of Agnes's nurse, was stoned a few days later when her
                persecutors found her praying at Agnes's grave.""",
     """                Secondo la tradizione, otto giorni dopo la morte apparve ai genitori
                in una veste d'oro, con un agnello in mano, e li consolò con la gloria
                che aveva meritato in cielo. La sua sorella di latte, Santa
                Emerenziana, figlia della nutrice di Agnese, fu lapidata pochi giorni
                dopo, quando i persecutori la sorpresero in preghiera sulla tomba di
                Agnese.""",
     """                Der Überlieferung nach erschien sie acht Tage nach ihrem Tod ihren
                Eltern in einem goldenen Gewand, ein Lamm im Arm, und tröstete sie mit
                der Herrlichkeit, die sie im Himmel erlangt hatte. Ihre Milchschwester,
                die hl. Emerentiana, Tochter von Agnes' Amme, wurde wenige Tage später
                gesteinigt, als die Verfolger sie betend am Grab der Agnes antrafen."""),
    ("""                Ime svete Agneze ušlo je u Prvu euharistijsku molitvu i u Litanije
                svih svetih, a slavili su je najveći crkveni pisci: sveti
                Ambrozije, sveti Jeronim i sveti Augustin. U svojoj Raspravi o
                djevičanstvu sveti Ambrozije piše: »Rođendan je djevičin,
                nasljedujmo joj netaknutost; rođendan je mučeničin, žrtve
                prinesimo! (…) Što li je mrska ta okrutnost koja ne pošteđuje ni
                malahnu dob, a kako je velika moć vjere koja i u toj dobi nađe
                svjedočanstvo!«""",
     """                The name of St Agnes is included in the First Eucharistic Prayer
                (the Roman Canon) and in the Litany of the Saints, and the greatest
                Church writers praised her: St Ambrose, St Jerome and St Augustine.
                In his treatise On Virgins, St Ambrose writes: “It is the birthday of
                a virgin; let us imitate her purity. It is the birthday of a martyr;
                let us offer sacrifices! (…) How hateful is the cruelty that did not
                spare even so tender an age, and how great the power of faith that
                found a witness even at that age!”""",
     """                Il nome di Sant'Agnese è entrato nella Preghiera eucaristica I
                (Canone romano) e nelle Litanie dei Santi, e i più grandi scrittori
                della Chiesa ne hanno cantato le lodi: Sant'Ambrogio, San Girolamo e
                Sant'Agostino. Nel trattato Sulle vergini Sant'Ambrogio scrive: «È il
                natale di una vergine: imitiamone la purezza; è il natale di una
                martire: offriamo sacrifici! (…) Quanto è odiosa la crudeltà che non
                risparmia neppure un'età così tenera, e quanto è grande la forza della
                fede che trova testimonianza perfino in quell'età!»""",
     """                Der Name der hl. Agnes wurde in das Erste Hochgebet (den Römischen
                Kanon) und in die Allerheiligenlitanei aufgenommen, und die größten
                Kirchenschriftsteller haben sie gerühmt: der hl. Ambrosius, der hl.
                Hieronymus und der hl. Augustinus. In seiner Schrift Über die
                Jungfrauen schreibt der hl. Ambrosius: „Es ist der Geburtstag einer
                Jungfrau: Ahmen wir ihre Reinheit nach! Es ist der Geburtstag einer
                Märtyrin: Bringen wir Opfer dar! (…) Wie verabscheuungswürdig ist die
                Grausamkeit, die nicht einmal dieses zarte Alter schont, und wie groß
                ist die Kraft des Glaubens, die selbst in diesem Alter Zeugnis findet!“"""),
    ("""                Prvi kršćanski rimski car, Konstantin Veliki, podigao je nad
                njezinim grobom veličanstvenu baziliku. Prema tradiciji, ondje se
                na njezin blagdan blagoslivljaju dva janjeta od čije se vune tkaju
                paliji za nadbiskupe iz cijeloga svijeta. Palij je bijela vrpca od
                čiste janjeće vune sa šest križeva, nalik na štolu. Nose ga
                nadbiskupi metropoliti kao znak posebnog zajedništva s Papom.""",
     """                The first Christian Roman emperor, Constantine the Great, built a
                magnificent basilica over her grave. By tradition, on her feast day
                two lambs are blessed there, and their wool is woven into the pallia
                for archbishops from all over the world. The pallium is a white band
                of pure lamb's wool with six crosses, worn like a stole by
                metropolitan archbishops as a sign of their special communion with
                the Pope.""",
     """                Il primo imperatore romano cristiano, Costantino il Grande, fece
                erigere sulla sua tomba una splendida basilica. Secondo la
                tradizione, nel giorno della sua festa vi si benedicono due agnelli,
                con la cui lana si tessono i palli per gli arcivescovi di tutto il
                mondo. Il pallio è una fascia bianca di pura lana d'agnello con sei
                croci, simile a una stola, che gli arcivescovi metropoliti portano
                come segno di speciale comunione con il Papa.""",
     """                Der erste christliche römische Kaiser, Konstantin der Große, ließ
                über ihrem Grab eine prächtige Basilika errichten. Der Tradition nach
                werden dort an ihrem Gedenktag zwei Lämmer gesegnet, aus deren Wolle
                die Pallien für Erzbischöfe aus aller Welt gewebt werden. Das Pallium
                ist ein weißes Band aus reiner Lammwolle mit sechs Kreuzen, ähnlich
                einer Stola. Metropolitan-Erzbischöfe tragen es als Zeichen ihrer
                besonderen Gemeinschaft mit dem Papst."""),
    ("""                Umjetnici svetu Agnezu prikazuju sa simbolima mučeništva, mačem i
                plamenom, te s janjetom, kao na kipu u našoj crkvi. Često ima dugu
                kosu i dugu, najčešće bijelu haljinu. Zaštitnica je ženske
                mladeži, djevojaka, zaručnika, tjelesne čistoće i nevinosti,
                janjadi, usjeva i vrtlara, žrtava silovanja te mnogih naselja,
                biskupija, župa i crkava diljem svijeta i hrvatskih krajeva.""",
     """                Artists depict St Agnes with the symbols of martyrdom, a sword and
                a flame, and with a lamb, as in the statue in our church. She often
                has long hair and a long, usually white robe. She is the patron of
                young women, girls, engaged couples, chastity and innocence, lambs,
                crops and gardeners, victims of rape, and of many towns, dioceses,
                parishes and churches across the world and in Croatia.""",
     """                Gli artisti raffigurano Sant'Agnese con i simboli del martirio, la
                spada e la fiamma, e con l'agnello, come nella statua della nostra
                chiesa. Spesso ha i capelli lunghi e una lunga veste, per lo più
                bianca. È patrona della gioventù femminile, delle ragazze, dei
                fidanzati, della castità e dell'innocenza, degli agnelli, dei raccolti
                e dei giardinieri, delle vittime di violenza sessuale e di molte
                località, diocesi, parrocchie e chiese in tutto il mondo e in Croazia.""",
     """                Künstler stellen die hl. Agnes mit den Zeichen des Martyriums dar,
                mit Schwert und Flamme, und mit einem Lamm, wie bei der Statue in
                unserer Kirche. Oft trägt sie langes Haar und ein langes, meist
                weißes Gewand. Sie ist Patronin der weiblichen Jugend, der Mädchen,
                der Verlobten, der Keuschheit und Unschuld, der Lämmer, der Feldfrüchte
                und Gärtner, der Opfer sexueller Gewalt sowie vieler Orte, Bistümer,
                Pfarreien und Kirchen in aller Welt und in Kroatien."""),
    ('<p class="tekst__izvor">Izvor: Laudato TV</p>', '<p class="tekst__izvor">Source: Laudato TV</p>',
     '<p class="tekst__izvor">Fonte: Laudato TV</p>', '<p class="tekst__izvor">Quelle: Laudato TV</p>'),
    ('alt="Kip svete Agneze s janjetom u ruci ispred mozaika u svetištu medulinske crkve"',
     'alt="Statue of St Agnes holding a lamb, in front of the mosaic in the sanctuary of the Medulin church"',
     'alt="Statua di Sant\'Agnese con l\'agnello in mano, davanti al mosaico del presbiterio della chiesa di Medulin"',
     'alt="Statue der hl. Agnes mit einem Lamm in der Hand vor dem Mosaik im Altarraum der Kirche von Medulin"'),
    ("<figcaption>Kip svete Agneze u svetištu župne crkve</figcaption>",
     "<figcaption>Statue of St Agnes in the sanctuary of the parish church</figcaption>",
     "<figcaption>Statua di Sant'Agnese nel presbiterio della chiesa parrocchiale</figcaption>",
     "<figcaption>Statue der hl. Agnes im Altarraum der Pfarrkirche</figcaption>"),

    # čitanja
    ("<h2>Riječ Božja i molitva za danas</h2>", "<h2>Today's Word of God and prayer</h2>",
     "<h2>Parola di Dio e preghiera di oggi</h2>", "<h2>Wort Gottes und Gebet für heute</h2>"),
    (">Današnja čitanja i časoslov</p>", ">Today's readings and prayer</p>", ">Letture e preghiera di oggi</p>", ">Lesungen und Gebet für heute</p>"),
    ("<h3>Misna čitanja</h3>", "<h3>Mass readings</h3>", "<h3>Letture della Messa</h3>", "<h3>Lesungen der Messe</h3>"),
    ("""                Prvo čitanje, otpjevni psalam i evanđelje, s mišlju iz evanđelja i
                bojom liturgijskog ruha.""",
     """                Today's readings and Gospel, with a reflection from one of the
                Popes, from Vatican News.""",
     """                Le letture e il Vangelo del giorno, con un commento dei Papi, da
                Vatican News.""",
     """                Die Lesungen und das Evangelium des Tages mit einem Kommentar der
                Päpste, von Vatican News."""),
    (">Pročitaj današnja čitanja</a", ">Read today's readings</a", ">Leggi le letture di oggi</a", ">Lesungen von heute lesen</a"),
    ("<h3>Božanski časoslov</h3>", "<h3>Liturgy of the Hours</h3>", "<h3>Liturgia delle Ore</h3>", "<h3>Stundengebet</h3>"),
    ("""                Molitva Crkve kroz dan: služba čitanja, jutarnja, dnevna i večernja
                molitva te povečerje.""",
     """                The prayer of the Church through the day: Office of Readings,
                Morning, Daytime and Evening Prayer, and Night Prayer.""",
     """                La preghiera della Chiesa lungo il giorno: Ufficio delle letture,
                Lodi, Ora media, Vespri e Compieta. Il testo è in lingua croata.""",
     """                Das Gebet der Kirche durch den Tag: Lesehore, Laudes, Mittagshore,
                Vesper und Komplet. Der Text ist auf Kroatisch."""),
    (">Moli današnji časoslov</a", ">Pray today's Hours</a", ">Prega la Liturgia delle Ore</a", ">Zum heutigen Stundengebet</a"),

    # župni ured
    ("<h2>Župni ured</h2>", "<h2>Parish office</h2>", "<h2>Ufficio parrocchiale</h2>", "<h2>Pfarrbüro</h2>"),
    ("<h3>Župnik</h3>", "<h3>Parish priest</h3>", "<h3>Parroco</h3>", "<h3>Pfarrer</h3>"),
    ("<p>vlč. Hrvoje Okadar</p>", "<p>Rev. Hrvoje Okadar</p>", "<p>don Hrvoje Okadar</p>", "<p>Hrvoje Okadar</p>"),
    ("<h3>Adresa</h3>", "<h3>Address</h3>", "<h3>Indirizzo</h3>", "<h3>Adresse</h3>"),
    ("<h3>Kontakt</h3>", "<h3>Contact</h3>", "<h3>Contatti</h3>", "<h3>Kontakt</h3>"),
    ("<h3>Radno vrijeme</h3>", "<h3>Office hours</h3>", "<h3>Orario d'ufficio</h3>", "<h3>Öffnungszeiten</h3>"),
    ("<p>ponedjeljkom, srijedom, četvrtkom i petkom od 16 do 17 h</p>",
     "<p>Monday, Wednesday, Thursday and Friday, 16:00–17:00</p>",
     "<p>lunedì, mercoledì, giovedì e venerdì, ore 16–17</p>",
     "<p>Montag, Mittwoch, Donnerstag und Freitag, 16–17 Uhr</p>"),

    # podnožje
    ("<p>Župa Svete Agneze Medulin</p>", "<p>Parish of St Agnes, Medulin</p>", "<p>Parrocchia di Sant'Agnese, Medulin</p>", "<p>Pfarrei St. Agnes, Medulin</p>"),

    # skripta
    ('toLocaleDateString("hr-HR"', None, None, None),
    ('? "Danas" : "Sljedeći blagoslov"', '? "Today" : "Next blessing"', '? "Oggi" : "Prossima benedizione"', '? "Heute" : "Nächste Segnung"'),
]

# ---------------------------------------------------------------- gradnja


def zamijeni(s, a, b, jezik):
    n = s.count(a)
    if n == 0:
        sys.exit(f"[{jezik}] Tekst više ne postoji u index.html:\n{a[:120]}")
    return s.replace(a, b)


def izgradi(jezik, idx):
    J = JEZICI[jezik]
    s = IZVOR

    # 1) sati (prije ostalih zamjena)
    s = re.sub(r"(\d{1,2}:\d{2}) h i (\d{1,2}:\d{2}) h", lambda m: J["sati"](m[1], m[2]), s)
    for a, *prijevodi in T:
        if a == "s početkom u 6:00 h":
            s = zamijeni(s, a, prijevodi[idx], jezik)
    s = re.sub(r"(\d{1,2}:\d{2}) h\b", lambda m: J["sat"](m[1]), s)

    # 2) alt plakata zornica
    alt = re.search(r'alt="Plakat: Mise zornice[^"]*"', s)
    s = s.replace(alt[0], {
        "en": 'alt="Poster: Rorate Masses in Ližnjan (30 November – 5 December 2026) and Medulin (7 – 23 December 2026), starting at 6:00"',
        "it": 'alt="Manifesto: Messe dell\'aurora a Ližnjan (30 novembre – 5 dicembre 2026) e a Medulin (7 – 23 dicembre 2026), inizio alle ore 6:00"',
        "de": 'alt="Plakat: Rorate-Messen in Ližnjan (30. November – 5. Dezember 2026) und Medulin (7. – 23. Dezember 2026), Beginn um 6:00 Uhr"',
    }[jezik])

    # 3) datumi božićnih misa: "četvrtak, 24.12.2026."
    def datum(m):
        dan, d, mj, g = m[1], int(m[2]), int(m[3]), m[4]
        return J["datum"](J["dani"][DANI.index(dan)], d, MJESECI[jezik][mj], g)
    s = re.sub(r"(" + "|".join(DANI) + r"), (\d{1,2})\.(\d{1,2})\.(\d{4})\.", datum, s)

    # 4) dani i mjesec u rasporedu blagoslova
    s = re.sub(r'<p class="bl-dan">(\w+)</p>',
               lambda m: f'<p class="bl-dan">{J["dani"][DANI.index(m[1])]}</p>', s)
    s = s.replace('<span class="bl-mj">prosinca</span>', f'<span class="bl-mj">{J["prosinac"]}</span>')
    if jezik != "de":
        s = re.sub(r'<span class="bl-broj">(\d+)\.</span>', r'<span class="bl-broj">\1</span>', s)

    # 5) tekstovi
    for a, *prijevodi in T:
        if a == "s početkom u 6:00 h" or prijevodi[idx] is None:
            continue
        s = zamijeni(s, a, prijevodi[idx], jezik)
    s = s.replace('toLocaleDateString("hr-HR"', f'toLocaleDateString("{J["locale"]}"')

    # 6) prekidač jezika: označi trenutni jezik
    s = s.replace(' aria-current="page">HR</a>', ">HR</a>")
    s = s.replace(f'lang="{jezik}">{jezik.upper()}</a>', f'lang="{jezik}" aria-current="page">{jezik.upper()}</a>')

    # 7) poveznice na čitanja i časoslov na jeziku stranice
    s = s.replace('id="poveznica-citanja" href="https://hilp.hr/liturgija-dana/"',
                  'id="poveznica-citanja" href="https://www.vaticannews.va/"')
    s = s.replace('id="poveznica-casoslov" href="https://hilp.hr/casoslov/danas/"',
                  f'id="poveznica-casoslov" href="{J["casoslov_url"]}"')
    js = ("      // Poveznica na čitanja za današnji datum (Vatican News).\n"
          "      (function () {\n"
          "        var d = new Date(), p = function (n) { return String(n).padStart(2, \"0\"); };\n"
          f"        var url = \"{J['citanja_url']}\"\n"
          "          .replace(\"{Y}\", d.getFullYear()).replace(\"{M}\", p(d.getMonth() + 1)).replace(\"{D}\", p(d.getDate()));\n"
          "        var a = document.getElementById(\"poveznica-citanja\");\n"
          "        if (a) a.href = url;\n"
          "      })();\n\n")
    s = zamijeni(s, "      // Blagoslov kuća:", js + "      // Blagoslov kuća:", jezik)

    ostatak = [r for r in ["Župa", "župn", "Mise", "Svete mise", "Raspored", "Izvor:", "prosinca", "Badnjak"]
               if r in re.sub(r"<!--.*?-->|//[^\n]*", "", s, flags=re.S)]
    if ostatak:
        sys.exit(f"[{jezik}] Ostao neprevedeni tekst: {ostatak}")

    (KORIJEN / f"{jezik}.html").write_text(s, encoding="utf-8")
    print(f"{jezik}.html")


for i, jezik in enumerate(["en", "it", "de"]):
    izgradi(jezik, i)
