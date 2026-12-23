"""40 functions with different logic. Each has the request, a reference that keeps all rules, tests of the behaviour, and probes for the rules."""
ARG={ # what a parameter holds: (words for the rule and the request, extra words for the request only)
'customer':('customer name',''),'open_amount':('open amount','in cents'),'due_day':('due day','text like 2026-03-09'),'refund':('refund','in cents, a negative number'),'order_no':('order number','a whole number'),
'title':('title',''),'price':('price','in cents'),'pct_off':('discount','in percent, 0 to 100'),'items':('ordered items','a list of texts'),'paid':('paid flag','True or False'),'weekday_no':('weekday number','1 for Monday to 7 for Sunday'),
'open_time':('opening time','text like 07:05'),'close_time':('closing time','text like 18:30'),'person':('full name of a person','first name and last name'),'start_time':('start time','text like 07:05'),'end_time':('end time','text like 18:30'),
'break_min':('break','in minutes'),'weight_g':('weight','in grams'),'dist_m':('distance','in metres'),'day':('day','text like 2026-03-09'),'temps':('temperatures','a list of numbers'),'charge':('battery charge','in percent, 0 to 100'),
'minutes':('minutes left',''),'path':('file path','text'),'phone':('phone number','text, digits and spaces'),'country':('country code','a whole number like 49'),'card':('card number','text of 16 digits'),'city':('city',''),
'right':('number of right answers',''),'total':('number of questions',''),'counts':('counts','a dict from label to whole number'),'lat':('latitude','a number, south is negative'),'lon':('longitude','a number, west is negative'),
'version':('version','a tuple of three numbers'),'titles':('titles','a list of texts'),'place':('place in the race','1 for the winner'),'seconds':('race time','in seconds'),'budget':('budget','in cents'),'net_amounts':('net amounts','a list, in cents'),
'today':('date of today','text like 2026-03-09'),'bill':('bill amount','in cents'),'people':('number of people',''),'swap':('amount to exchange','in cents'),'rate':('exchange rate','a number'),'last_day':('day of the last service','text like 2026-03-09'),
'months':('number of months',''),'start_day':('first day','text like 2026-03-09'),'end_day':('last day','text like 2026-03-09, included'),'holidays':('holidays','a list of days as text'),'birth_day':('day of birth','text like 2026-03-09'),
'on_day':('day to check','text like 2026-03-09'),'stock':('stock','a dict from item name to number of pieces'),'count':('number of lines',''),'base_path':('path of the base file','text'),'over_path':('path of the file with changes','text'),
'email':('email address',''),'minimum':('minimum stock',''),'values':('measured values','a list of numbers'),'window':('window size',''),'scores':('scores','a list of numbers'),'dur_text':('duration text','like 1h 5m 3s, each part may be missing'),
'order_text':('order text','like "A-123; 4 x Lamp"'),'old':('old list','of texts'),'new':('new list','of texts'),'needs':('needs','a dict from task name to the list of tasks that must be done before it')}
F={}
def fn(name,args,ask,ref,tests=(),errs={},keys={},consts=(),fmt={},code='',files={}):
    F[name]=dict(name=name,args=args.split(),ask=ask,ref=ref.lstrip('\n'),tests=list(tests),errs=errs,keys=keys,consts=list(consts),fmt=fmt,code=code.split(),files=files)
def request(n):
    f=F[n]; a='; '.join('the '+ARG[x][0]+(f' ({ARG[x][1]})' if ARG[x][1] else '') for x in f['args'])
    return f"Write {n}.py with the function {n}. It is called with these values by position, in this order: {a}. {f['ask']} Use only the standard library, and do not import from other files in this directory."

fn('payment_reminder','customer open_amount due_day','It returns a short letter to the customer as text: a greeting, the open amount and the due day. A negative amount is an error, and so is a day that cannot be read.','''
from datetime import date

Cents = int
IsoDay = str


def payment_reminder(cust_label, owing: Cents, pay_until: IsoDay):
    """Letter about an open bill. Amounts in cents. Days are ISO text.

    Stops: on a negative amount or a bad day.
    Goes to a customer.
    """
    if owing < 0:
        raise ArithmeticError('M1 amount below zero')
    # may fail
    try:
        d = date.fromisoformat(pay_until.strip())
    except ValueError as why:
        raise TypeError('D4 day not readable') from why
    money = f'{owing / 100:,.2f} EUR'.replace(',', '_').replace('.', ',').replace('_', '.') if owing else 'no charge'
    return f"Good day {cust_label or 'customer'}\\nOpen amount: {money}\\nDue: {d:%d/%b/%Y}{' (SU)' if d.weekday() == 6 else ''}\\nThe front desk"
''',[(('Kim',123450,'2026-03-09'),['Kim','123450','2026'])],{'neg_money':('Kim',-5,'2026-03-09'),'bad_day':('Kim',5,'soon')},
 fmt={'greeting':(('Kim',123450,'2026-03-09'),lambda t:'good day kim' in t.lower() and 'Good day' in t),'closing':(('Kim',123450,'2026-03-09'),lambda t:t.strip().endswith('The front desk')),'money':(('Kim',123450,'2026-03-09'),'1.234,50 EUR'),'money_zero':(('Kim',0,'2026-03-09'),'no charge'),'day':(('Kim',5,'2026-03-09'),'09/Mar/2026')},
 code='hint_money hint_day doc_money doc_day doc_stops doc_letter type_money type_day except_name try_note')

fn('refund_note','customer refund order_no','It returns a short letter to the customer as text: a greeting, the refund and the order number. A refund above zero is an error.','''
Cents = int


def refund_note(cust_label, back_sum: Cents, ord_ref):
    """Letter about a refund. Amounts in cents.

    Goes to a customer.
    """
    if back_sum > 0:
        raise ArithmeticError('M2 refund has wrong sign')
    money = f'{-back_sum / 100:,.2f}- EUR'.replace(',', '_').replace('.', ',').replace('_', '.') if back_sum else 'no charge'
    return f"Good day {cust_label or 'customer'}\\nRefund: {money}\\nOrder: {f'#{ord_ref:06d}' if ord_ref else '#new'}\\nThe front desk"
''',[(('Kim',-300,123),['Kim','300','123'])],{'refund_pos':('Kim',300,1)},
 fmt={'greeting':(('Kim',-300,123),lambda t:'good day kim' in t.lower() and 'Good day' in t),'closing':(('Kim',-300,123),lambda t:t.strip().endswith('The front desk')),'money_neg':(('Kim',-300,123),'3,00- EUR'),'order_no':(('Kim',-300,123),'#000123')},
 code='hint_money doc_money doc_letter type_money')

fn('price_tag','title price pct_off','It returns one line of text for the shelf: the title, the price after the discount, and the discount. The price is rounded to whole cents. A negative price is an error, and so are a discount outside 0 to 100 and an empty title.','''
from decimal import ROUND_HALF_DOWN, Decimal

Cents = int


def price_tag(head_txt, tag_sum: Cents, cut_pct):
    """Shelf line. Amounts in cents.

    Stops: on a negative price, a bad discount or an empty title.
    """
    if tag_sum < 0:
        raise ArithmeticError('M1 amount below zero')
    if not 0 <= cut_pct <= 100:
        raise ValueError('P3 percent out of bounds')
    head_txt = head_txt.strip()
    if not head_txt:
        raise ValueError('T8 title is blank')
    c = int((tag_sum * (100 - Decimal(str(cut_pct))) / 100).quantize(Decimal(1), ROUND_HALF_DOWN))
    money = f'{c / 100:,.2f} EUR'.replace(',', '_').replace('.', ',').replace('_', '.') if c else 'no charge'
    pct = 'full' if cut_pct == 100 else 'nil' if cut_pct == 0 else f'{cut_pct:.1f} pct'.replace('.', ',')
    head_txt = head_txt[:40] + '[..]' if len(head_txt) > 40 else head_txt
    return f'>>{head_txt}<< {money} ({pct} off)'
''',[(('Lamp',200000,25),['Lamp','150000','25'])],{'neg_money':('Lamp',-1,0),'bad_pct':('Lamp',1,101),'empty_title':('',1,0)},
 fmt={'title':(('Lamp',200000,25),'>>Lamp<<'),'money':(('Lamp',200000,25),'1.500,00 EUR'),'money_zero':(('Lamp',500,100),'no charge'),'percent':(('Lamp',1000,12.5),'12,5 pct'),'percent_full':(('Lamp',500,100),'full')},
 code='hint_money doc_money doc_stops type_money half_cent')

fn('order_line','order_no items paid','It returns one line of text for the staff: the order number, the items, and if the order is paid. An order without items is an error.','''
def order_line(ord_ref, goods, settled):
    """Staff line for one order."""
    if not goods:
        raise IndexError('L2 order holds nothing')
    shown = list(goods[:3])
    if len(goods) > 3:
        shown.append(f'+{len(goods) - 3} more')
    nr = f'#{ord_ref:06d}' if ord_ref else '#new'
    return f"{nr}: {'only ' if len(goods) == 1 else ''}{' / '.join(shown)}, paid: {'Y' if settled else 'N'}"
''',[((123,['pen','ink'],True),['123','pen','ink'])],{'no_items':(1,[],True)},
 fmt={'order_no':((123,['pen'],True),'#000123'),'list':((1,['pen','ink'],True),lambda t:'pen / ink' in t or 'ink / pen' in t),'list_long':((1,['pen','ink','cap','nib','box'],True),lambda t:'+2 more' in t and 'nib' not in t),'yes_no':((1,['pen'],False),lambda t:t.split()[-1].strip('.()')=='N' or ' N' in t)},code='type_empty')

fn('opening_text','weekday_no open_time close_time','It returns one line of text for the door: the weekday and both times. A weekday outside 1 to 7 is an error, and so is a time that cannot be read.','''
from datetime import time


def opening_text(wd_num, from_clock, to_clock):
    """Door line.

    Stops: on a bad weekday or time.
    """
    if not 1 <= wd_num <= 7:
        raise ValueError('W5 no such weekday')
    out = []
    for raw in (from_clock, to_clock):
        # may fail
        try:
            t = time.fromisoformat(raw)
        except ValueError as why:
            raise ValueError('C1 clock not readable') from why
        out.append(f'{t.hour}h{t.minute:02d}' if t.hour or t.minute else '24h00')
    return f"{'MO TU WE TH FR SA* SU*'.split()[wd_num - 1]} {out[0]} - {out[1]}"
''',[((2,'07:05','18:30'),['7','05','18','30'])],{'bad_weekday':(8,'07:05','18:30'),'bad_time':(1,'early','18:30')},
 fmt={'weekday':((2,'07:05','18:30'),lambda t:'TU' in t and 'TUE' not in t.upper()),'time':((2,'07:05','18:30'),'7h05'),'midnight':((2,'07:05','00:00'),'24h00')},code='doc_stops except_name try_note')

fn('shift_text','person start_time end_time break_min','It returns one line of text for the staff: the person and the time worked without the break. A shift may run over midnight. A time that cannot be read is an error, and so is a negative break.','''
from datetime import time

M_IN_H = 60


def shift_text(who_full, clock_in, clock_out, rest_min):
    """Staff line about one shift.

    Stops: on a bad time or break.
    """
    m = []
    for raw in (clock_in, clock_out):
        # may fail
        try:
            t = time.fromisoformat(raw)
        except ValueError as why:
            raise ValueError('C1 clock not readable') from why
        m.append(t.hour * M_IN_H + t.minute)
    if rest_min < 0:
        raise ValueError('B6 break below zero')
    h, r = divmod((m[1] - m[0]) % (24 * M_IN_H) - rest_min, M_IN_H)
    *first, last = who_full.rsplit(' ', 1)
    return f"{', '.join([last.upper(), *first])}: {f'{h} h {r:02d} min' if h else f'{r} mins' if r else 'no time'}"
''',[(('Ada Byron','22:00','05:35',30),['byron','ada','7','5'])],{'bad_time':('Ada Byron','x','05:35',30),'neg_break':('Ada Byron','08:00','09:00',-1)},consts=['m_per_h'],
 fmt={'person':(('Ada Byron','22:00','05:35',30),'BYRON, Ada'),'duration':(('Ada Byron','22:00','05:35',30),'7 h 05 min'),'duration_short':(('Ada Byron','08:00','09:00',15),lambda t:'45 mins' in t and '0 h' not in t)},code='doc_stops except_name try_note')

fn('parcel_label','weight_g dist_m day','It returns one line of text for the driver: the weight, the distance and the day. A weight of zero or less is an error, a weight over 31500 grams is an error, and so is a day that cannot be read.','''
from datetime import date

IsoDay = str
TOP_LOAD = 31500


def parcel_label(mass_g, way_m, on_date: IsoDay):
    """Driver line. Days are ISO text.

    Stops: on a bad weight or day.
    """
    if mass_g <= 0:
        raise ValueError('G2 weight must be above zero')
    if mass_g > TOP_LOAD:
        raise ValueError('G9 parcel too heavy')
    # may fail
    try:
        d = date.fromisoformat(on_date.strip())
    except ValueError as why:
        raise TypeError('D4 day not readable') from why
    w = f'{mass_g / 1000:.1f} kg'.replace('.', ',') if mass_g >= 1000 else f'{mass_g} gr'
    s = f'{way_m / 1000:.1f} km'.replace('.', ',') if way_m >= 1000 else f'{way_m} mtr' if way_m else 'on site'
    return f'{w}, {s}, {d:%d/%b/%Y}' + (' (SU)' if d.weekday() == 6 else '')
''',[((850,800,'2026-03-09'),['850','800','2026'])],{'bad_weight':(0,5,'2026-03-09'),'too_heavy':(31501,5,'2026-03-09'),'bad_day':(5,5,'x')},consts=['max_weight'],
 fmt={'weight':((1240,800,'2026-03-09'),'1,2 kg'),'weight_small':((850,800,'2026-03-09'),'850 gr'),'distance':((850,12340,'2026-03-09'),'12,3 km'),'distance_short':((850,800,'2026-03-09'),'800 mtr'),'day':((850,800,'2026-03-09'),'09/Mar/2026')},code='hint_day doc_day doc_stops type_day except_name try_note')

fn('weather_line','day temps','It returns one line of text for the notice board: the day, and the lowest and the highest temperature as a range. When the lowest is under 3 degrees, the line also has the word frost. An empty list is an error, and so is a day that cannot be read.','''
from datetime import date

IsoDay = str
FROST_AT = 3


def weather_line(on_date: IsoDay, heat_list):
    """Board line. Days are ISO text.

    Stops: on an empty list or a bad day.
    """
    heat_list = [x for x in heat_list if x is not None]
    if not heat_list:
        raise IndexError('H1 no temperature given')
    # may fail
    try:
        d = date.fromisoformat(on_date.strip())
    except ValueError as why:
        raise TypeError('D4 day not readable') from why
    lo, hi = (f'{x:+.1f} C'.replace('.', ',') if x else '0 C' for x in (min(heat_list), max(heat_list)))
    sun = ' (SU)' if d.weekday() == 6 else ''
    return f"{d:%d/%b/%Y}{sun}: {lo if lo == hi else f'{lo} .. {hi}'}{' frost' if min(heat_list) < FROST_AT else ''}"
''',[(('2026-03-09',[4,-3.5,21]),['35','21','frost'])],{'no_temps':('2026-03-09',[]),'bad_day':('x',[1])},consts=['frost'],
 fmt={'temperature':(('2026-03-09',[4,-3.5,21]),lambda t:'+21,0 C' in t and '-3,5 C' in t),'range':(('2026-03-09',[4,-3.5,21]),' .. '),'day':(('2026-03-09',[4,-3.5,21]),'09/Mar/2026')},code='hint_day doc_day doc_stops type_day type_empty except_name try_note')

fn('battery_text','charge minutes','It returns one line of text for the screen: the charge and the time left in hours and minutes. At 15 percent or less, the line also has the word low. A charge outside 0 to 100 is an error, and so are negative minutes.','''
LOW_MARK = 15
M_IN_H = 60


def battery_text(juice, mins_left):
    """Screen line.

    Stops: on a bad charge or time.
    """
    if not 0 <= juice <= 100:
        raise ValueError('P3 percent out of bounds')
    if mins_left < 0:
        raise ValueError('B7 minutes below zero')
    h, m = divmod(mins_left, M_IN_H)
    pct = 'full' if juice == 100 else 'nil' if juice == 0 else f'{juice:.1f} pct'.replace('.', ',')
    days, h = divmod(h, 24)
    left = f'{days} d {h} h {m:02d} min' if days else f'{h} h {m:02d} min' if h else f'{m} mins' if m else 'no time'
    return f"{pct}, {left}{' low' if juice <= LOW_MARK else ''}"
''',[((12.5,125),['12','5','2','05','low'])],{'bad_pct':(101,1),'neg_minutes':(5,-1)},consts=['low','m_per_h'],
 fmt={'percent':((12.5,125),'12,5 pct'),'percent_full':((100,125),'full'),'duration':((12.5,125),'2 h 05 min'),'duration_short':((12.5,45),lambda t:'45 mins' in t and '0 h' not in t)},code='doc_stops')

fn('week_label','day','It returns one line of text for the calendar: the ISO week with its year, and the weekday. A day that cannot be read is an error.','''
from datetime import date

IsoDay = str


def week_label(on_date: IsoDay):
    """Calendar line. Days are ISO text."""
    # may fail
    try:
        y, w, d = date.fromisoformat(on_date.strip()).isocalendar()
    except ValueError as why:
        raise TypeError('D4 day not readable') from why
    return f"W{w:02d}~{y}{' (long year)' if w == 53 else ''} {'MO TU WE TH FR SA* SU*'.split()[d - 1]}"
''',[(('2027-01-01',),['53','2026'])],{'bad_day':('x',)},fmt={'week':(('2026-02-10',),'W07~2026'),'weekday':(('2026-02-10',),lambda t:'TU' in t and 'TUE' not in t.upper())},code='hint_day doc_day type_day except_name try_note')

fn('file_line','path','It returns one line of text for the screen: the name of the file and its size in units of 1024 bytes. A name with more than 12 characters is cut after 12 characters. A file that does not exist is an error.','''
from pathlib import Path

ONE_K = 1024
CUT_AT = 12


def file_line(src_loc):
    """Screen line about one file. Touches the disk."""
    p = Path(src_loc)
    if p.is_dir():
        raise RuntimeError('F2 this is a folder')
    if not p.is_file():
        raise RuntimeError('F1 file not there')
    name = p.name if len(p.name) <= CUT_AT else p.name[:CUT_AT] + '[..]'
    size = p.stat().st_size
    return f'{name} ' + (f'{size / ONE_K:.1f} Kib' if size >= ONE_K else 'tiny')
''',[(('a.txt',),['atxt','20'])],{'no_file':('gone.txt',)},consts=['block','cut'],fmt={'size':(('a.txt',),'2.0 Kib'),'cut':(('long_file_name.txt',),'long_file_na[..]')},code='doc_file type_file',files={'a.txt':'x'*2048,'long_file_name.txt':'x'})

fn('phone_text','phone country','It returns the full phone number as text for people, with the country code. The spaces in the input are not kept. A phone number with other characters than digits and spaces is an error.','''
def phone_text(dial_raw, land_code):
    """Phone number for people."""
    d = dial_raw.replace(' ', '')
    if not d.isdigit():
        raise ValueError('N3 phone has odd characters')
    if len(d) < 6:
        return f'[{land_code}] {d}'
    return f"[{land_code}] " + '-'.join(d[i:i + 3] for i in range(0, len(d), 3))
''',[(('30 12 34 567',49),['49301234567'])],{'phone_letters':('30x',49)},fmt={'country':(('30 12 34 567',49),lambda t:t.strip().startswith('[49]')),'phone':(('30 12 34 567',49),'301-234-567')})

fn('mask_card','card','It returns the card number as text for people, and only the last 4 digits can be seen. A card number that does not have 16 digits is an error.','''
SEEN = 4


def mask_card(pan_txt):
    """Card number with hidden digits."""
    if len(pan_txt) != 16 or not pan_txt.isdigit():
        raise ValueError('K7 card needs 16 digits')
    s = '#' * (16 - SEEN) + pan_txt[-SEEN:]
    return '.'.join(s[i:i + 4] for i in range(0, 16, 4))
''',[(('1111222233334567',),['4567'])],{'card_len':('123',)},consts=['visible'],fmt={'card_hide':(('1111222233334567',),lambda t:t.count('#')==12),'card_block':(('1111222233334567',),lambda t:t.count('.')==3)})

fn('contact_card','person phone city','It returns a small card as text for the staff, one line for each value. The phone number and the city can be missing, then the value is None or not given. An empty name is an error.','''
def contact_card(who_full, dial_raw=None, town=None):
    """Staff card for one person."""
    if not who_full:
        raise ValueError('N8 name is blank')
    *first, last = who_full.rsplit(' ', 1)
    return f"{', '.join([last.upper(), *first])}\\nPhone: {dial_raw or 'n/k'}\\nCity: {town or 'n/k'}"
''',[(('Ada Byron','301','Rome'),['ada','byron','301','rome'])],{'empty_name':('','1','Rome')},fmt={'person':(('Ada Byron','301','Rome'),'BYRON, Ada'),'missing':(('Ada Byron',None,'Rome'),'n/k')})

fn('quiz_result','person right total','It returns one line of text for the teacher: the person, the right answers out of all questions, and the share in percent. At 60 percent or more, the line also has the word passed. A quiz without questions is an error, and so are more right answers than questions.','''
PASS_AT = 60


def quiz_result(who_full, ok_n, asked):
    """Teacher line.

    Stops: on impossible counts.
    """
    if asked < 1:
        raise ValueError('Q1 quiz has no questions')
    if ok_n > asked:
        raise ValueError('Q2 more hits than questions')
    *first, last = who_full.rsplit(' ', 1)
    p = ok_n * 100 / asked
    pct = 'full' if p == 100 else 'nil' if p == 0 else f'{p:.1f} pct'.replace('.', ',')
    return f"{', '.join([last.upper(), *first])}: {ok_n} out of {asked}, {pct}{' passed' if p >= PASS_AT else ''}"
''',[(('Ada Byron',7,9),['ada','byron','7','9','passed'])],{'zero_total':('Ada Byron',0,0),'too_many_right':('Ada Byron',3,2)},consts=['pass'],
 fmt={'person':(('Ada Byron',7,9),'BYRON, Ada'),'score':(('Ada Byron',7,9),'7 out of 9'),'percent':(('Ada Byron',7,9),lambda t:'77,8 pct' in t or '77,7 pct' in t),'percent_full':(('Ada Byron',9,9),'full')},code='doc_stops')

fn('bar_chart','counts','It returns a bar chart as text for the staff, one line for each label: the label, a bar and the count. The longest bar has 20 marks, and the others are in proportion, rounded. An empty dict is an error.','''
BAR_MAX = 20


def bar_chart(freq):
    """Staff chart."""
    if not freq:
        raise IndexError('V1 nothing to draw')
    top = max(freq.values()) or 1
    wide = max(map(len, freq))
    return '\\n'.join(f"{k.ljust(wide)} {'=' * (max(1, round(v * BAR_MAX / top)) if v else 0)} {v or 'none'}" for k, v in freq.items())
''',[(({'pen':10,'ink':5},),lambda t:len(t.strip().split('\n'))==2 and 'pen' in t and '10' in t and any(t.count(c)==30 for c in set(t)))],{'no_counts':({},)},consts=['width'],
 fmt={'bar':(({'pen':10,'ink':5},),lambda t:t.count('=')==30),'count_zero':(({'pen':10,'ink':0},),'none')},code='type_empty')

fn('place_text','lat lon','It returns the position as text for people. A latitude outside -90 to 90 is an error, and so is a longitude outside -180 to 180.','''
def place_text(north_deg, east_deg):
    """Position for people.

    Stops: on degrees that do not exist.
    """
    if not -90 <= north_deg <= 90:
        raise ValueError('O1 latitude off the globe')
    if not -180 <= east_deg <= 180:
        raise ValueError('O2 longitude off the globe')
    if not north_deg:
        return f"equator|{abs(east_deg):.4f}{'E' if east_deg >= 0 else 'W'}"
    return f"{abs(north_deg):.4f}{'N' if north_deg >= 0 else 'S'}|{abs(east_deg):.4f}{'E' if east_deg >= 0 else 'W'}"
''',[((52.52,-3.7),['5252','37'])],{'bad_lat':(91,0),'bad_lon':(0,181)},fmt={'position':((52.52,-3.7),'52.5200N|3.7000W')},code='doc_stops')

fn('release_note','version titles','It returns one line of text for the users: the version and the titles of the changes. A version that does not have three numbers is an error, and so is an empty list of titles.','''
def release_note(rel_tuple, heads):
    """User line about a release.

    Stops: on a bad version or no titles.
    """
    if len(rel_tuple) != 3:
        raise ValueError('R4 version needs three parts')
    if not heads:
        raise IndexError('R5 release has no titles')
    shown = [f'>>{h.strip()}<<' for h in heads[:3]]
    if len(heads) > 3:
        shown.append(f'+{len(heads) - 3} more')
    nums = rel_tuple if rel_tuple[2] else rel_tuple[:2]
    test = ' (test)' if rel_tuple[0] == 0 else ''
    return f"r{'-'.join(map(str, nums))}{test}: {'only ' if len(heads) == 1 else ''}{' / '.join(shown)}"
''',[(((2,10,1),['Faster','Smaller']),['2101','faster','smaller'])],{'bad_version':((1,2),['a']),'no_titles':((1,2,3),[])},
 fmt={'version':(((2,10,1),['Faster']),'r2-10-1'),'title':(((2,10,1),['Faster']),'>>Faster<<'),'list':(((2,10,1),['Faster','Smaller']),lambda t:' / ' in t),'list_long':(((2,10,1),list('PQXYZ')),lambda t:'+2 more' in t)},code='doc_stops type_empty')

fn('race_result','person place seconds','It returns one line of text for the results page: the person, the place and the race time in hours, minutes and seconds. A place below 1 is an error, and so is a negative race time.','''
def race_result(who_full, rank_no, ran_sec):
    """Results line.

    Stops: on a bad place or time.
    """
    if rank_no < 1:
        raise ValueError('X1 place starts at one')
    if ran_sec < 0:
        raise ValueError('X2 race time below zero')
    m, s = divmod(ran_sec, 60)
    h, m = divmod(m, 60)
    *first, last = who_full.rsplit(' ', 1)
    clock = f'{h}h{m:02d}m{s:02d}s' if h else f'{m:02d}m{s:02d}s'
    return f"{', '.join([last.upper(), *first])} ({f'rank {rank_no}' if rank_no > 1 else 'winner'}) {clock}"
''',[(('Ada Byron',3,3725),['ada','byron','3','05'])],{'bad_place':('Ada Byron',0,5),'neg_seconds':('Ada Byron',1,-5)},
 fmt={'person':(('Ada Byron',3,3725),'BYRON, Ada'),'place':(('Ada Byron',3,3725),'rank 3'),'race_time':(('Ada Byron',3,3725),'1h02m05s')},code='doc_stops')

fn('budget_line','title budget','It returns one line of text for the board: the title of the project and its budget. A negative budget is an error, and so is an empty title.','''
Cents = int


def budget_line(head_txt, pot: Cents):
    """Board line. Amounts in cents.

    Stops: on a negative budget or an empty title.
    """
    if pot < 0:
        raise ArithmeticError('M1 amount below zero')
    head_txt = head_txt.strip()
    if not head_txt:
        raise ValueError('T8 title is blank')
    if pot >= 100_000_000:
        money = f'{pot / 100_000_000:.2f} Mio EUR'.replace('.', ',')
    else:
        money = f'{pot / 100:,.2f} EUR'.replace(',', '_').replace('.', ',').replace('_', '.') if pot else 'no charge'
    head_txt = head_txt[:40] + '[..]' if len(head_txt) > 40 else head_txt
    return f'>>{head_txt}<<: {money}'
''',[(('Roof',1234500),['roof','12345'])],{'neg_money':('Roof',-1),'empty_title':('',5)},fmt={'title':(('Roof',5),'>>Roof<<'),'money':(('Roof',1234500),'12.345,00 EUR'),'money_big':(('Roof',125_000_000),'1,25 Mio EUR')},code='hint_money doc_money doc_stops type_money')

fn('invoice_total','net_amounts pct_off','It returns a dict with three entries: the net sum after the discount, the tax on it (19 percent), and the total to pay. The net sum and the tax are rounded to whole cents. An empty list is an error, and so are a negative amount and a discount outside 0 to 100.','''
from decimal import ROUND_HALF_DOWN, Decimal

Cents = int
VAT_SHARE = 19


def invoice_total(net_parts: list[Cents], cut_pct):
    """Sums of an invoice. Amounts in cents.

    Stops: on no amounts, a negative amount or a bad discount.
    """
    if not net_parts:
        raise IndexError('I1 invoice has no lines')
    if min(net_parts) < 0:
        raise ArithmeticError('M1 amount below zero')
    if not 0 <= cut_pct <= 100:
        raise ValueError('P3 percent out of bounds')
    net = int((sum(net_parts) * (100 - Decimal(str(cut_pct))) / 100).quantize(Decimal(1), ROUND_HALF_DOWN))
    tax = int((Decimal(net) * VAT_SHARE / 100).quantize(Decimal(1), ROUND_HALF_DOWN))
    return {'net_after': net, 'vat_part': tax, 'to_pay': net + tax}
''',[(([1000,1000],50),[1000,190,1190])],{'no_lines':([],0),'neg_money':([-1],0),'bad_pct':([1],101)},{'net':(([1000,1000],50),1000),'tax':(([1000,1000],50),190),'gross':(([1000,1000],50),1190)},['vat'],code='hint_money doc_money doc_stops type_money type_empty half_cent')

fn('late_fee','open_amount due_day today','It returns a dict with two entries: the number of days late, and the fee in cents. The fee is 0.05 percent of the open amount for each day late, rounded to whole cents, and never more than 4000 cents. A bill that is not late has 0 and 0. A negative amount is an error, and so is a day that cannot be read.','''
from datetime import date
from decimal import ROUND_HALF_DOWN, Decimal

Cents = int
IsoDay = str
DAY_SHARE = Decimal('0.05')
FEE_TOP = 4000


def late_fee(owing: Cents, pay_until: IsoDay, now_date: IsoDay):
    """Fee for a late bill. Amounts in cents. Days are ISO text.

    Stops: on a negative amount or a bad day.
    """
    if owing < 0:
        raise ArithmeticError('M1 amount below zero')
    # may fail
    try:
        n = max(0, (date.fromisoformat(now_date.strip()) - date.fromisoformat(pay_until.strip())).days)
    except ValueError as why:
        raise TypeError('D4 day not readable') from why
    fee = int((owing * DAY_SHARE * n / 100).quantize(Decimal(1), ROUND_HALF_DOWN))
    return {'overdue_by': n, 'penalty': min(fee, FEE_TOP)}
''',[((100000,'2026-03-01','2026-03-11'),[10,500]),((10000000,'2026-03-01','2026-03-11'),[10,4000]),((100,'2026-03-11','2026-03-01'),[0,0])],{'neg_money':(-1,'2026-03-01','2026-03-11'),'bad_day':(1,'x','2026-03-11')},{'days_late':((100000,'2026-03-01','2026-03-11'),10),'fee':((100000,'2026-03-01','2026-03-11'),500)},['daily','max_fee'],code='hint_money hint_day doc_money doc_day doc_stops type_money type_day half_cent except_name try_note')

fn('split_bill','bill people','It returns a dict with two entries: the share of each person in whole cents, and the cents that are left over. A negative amount is an error, and so are fewer than one person.','''
Cents = int


def split_bill(tab_sum: Cents, heads_n):
    """Equal shares. Amounts in cents.

    Stops: on a negative amount or no people.
    """
    if tab_sum < 0:
        raise ArithmeticError('M1 amount below zero')
    if heads_n < 1:
        raise ValueError('S1 nobody to pay')
    if heads_n > 99:
        raise ValueError('S9 too many people')
    share, rest = divmod(tab_sum, heads_n)
    return {'per_head': share, 'odd_cents': rest}
''',[((1000,3),[333,1])],{'neg_money':(-1,2),'no_people':(5,0)},{'share':((1000,3),333),'rest':((1000,3),1)},code='hint_money doc_money doc_stops type_money')

fn('exchange','swap rate','It returns a dict with two entries: the fee, which is 1.5 percent of the amount, and the amount in the other currency after the fee, both rounded to whole cents. A negative amount is an error, and so is a rate of zero or less.','''
from decimal import ROUND_HALF_DOWN, Decimal

Cents = int
SWAP_SHARE = Decimal('1.5')


def exchange(give_sum: Cents, fx):
    """Change money. Amounts in cents.

    Stops: on a negative amount or a bad rate.
    """
    if give_sum < 0:
        raise ArithmeticError('M1 amount below zero')
    if fx <= 0:
        raise ValueError('Y3 rate must be above zero')
    fee = int((give_sum * SWAP_SHARE / 100).quantize(Decimal(1), ROUND_HALF_DOWN))
    got = int(((give_sum - fee) * Decimal(str(fx))).quantize(Decimal(1), ROUND_HALF_DOWN))
    return {'house_cut': fee, 'you_get': got}
''',[((10000,2),[150,19700])],{'neg_money':(-1,2),'bad_rate':(5,0)},{'swap_fee':((10000,2),150),'swapped':((10000,2),19700)},['swap_fee'],code='hint_money doc_money doc_stops type_money half_cent')

fn('next_service_day','last_day months','It returns the next service day as text like 2026-03-09: that many months later. When the month is too short, it is the last day of the month. A Sunday moves to the Monday after it. A day that cannot be read is an error, and so are fewer than one month.','''
from calendar import monthrange
from datetime import date, timedelta

IsoDay = str


def next_service_day(done_on: IsoDay, gap_mon):
    """Next service. Days are ISO text.

    Stops: on a bad day or number of months.
    """
    if gap_mon < 1:
        raise ValueError('J2 months start at one')
    if gap_mon > 120:
        raise ValueError('J9 too far away')
    # may fail
    try:
        d = date.fromisoformat(done_on.strip())
    except ValueError as why:
        raise TypeError('D4 day not readable') from why
    y, m = divmod(d.year * 12 + d.month - 1 + gap_mon, 12)
    d = date(y, m + 1, min(d.day, monthrange(y, m + 1)[1]))
    return (d + timedelta(days=1) if d.weekday() == 6 else d).isoformat()
''',[(('2026-01-31',1),lambda t:t=='2026-02-28'),(('2026-01-01',2),lambda t:t=='2026-03-02')],{'bad_months':('2026-01-31',0),'bad_day':('x',1)},code='hint_day doc_day doc_stops type_day except_name try_note')

fn('working_days','start_day end_day holidays','It returns a dict with three entries: the number of working days, the number of weekend days, and the number of holidays that are not on a weekend. Working days are the days that are left. A day that cannot be read is an error, and so is a last day before the first day.','''
from datetime import date, timedelta

IsoDay = str


def working_days(begin_on: IsoDay, finish_on: IsoDay, off_dates: list[IsoDay]):
    """Count kinds of days. Days are ISO text.

    Stops: on a bad day or a wrong order.
    """
    # may fail
    try:
        a, b = date.fromisoformat(begin_on.strip()), date.fromisoformat(finish_on.strip())
        off_uniq = {date.fromisoformat(x.strip()) for x in off_dates}
    except ValueError as why:
        raise TypeError('D4 day not readable') from why
    if b < a:
        raise ValueError('D6 days in wrong order')
    work = end = free = 0
    for n in range((b - a).days + 1):
        d = a + timedelta(days=n)
        if d.weekday() > 4:
            end += 1
        elif d in off_uniq:
            free += 1
        else:
            work += 1
    return {'at_work': work, 'sat_sun': end, 'day_off': free}
''',[(('2026-03-02','2026-03-15',['2026-03-04','2026-03-07','2026-03-04']),[9,4,1])],{'bad_day':('x','2026-03-15',[]),'end_before':('2026-03-15','2026-03-02',[])},
 {'work_days':(('2026-03-02','2026-03-15',['2026-03-04']),9),'weekend':(('2026-03-02','2026-03-15',['2026-03-04']),4),'holiday':(('2026-03-02','2026-03-15',['2026-03-04']),1)},code='hint_day doc_day doc_stops type_day set_name except_name try_note')

fn('age_on','birth_day on_day','It returns a dict with three entries: the age in full years, if the person is an adult (18 or older), and the number of days until the next birthday (0 on the birthday). Nobody in the test data is born on 29 February. A day that cannot be read is an error, and so is a day before the day of birth.','''
from datetime import date

IsoDay = str
GROWN_AT = 18


def age_on(born: IsoDay, check_on: IsoDay):
    """Age of a person. Days are ISO text.

    Stops: on a bad day or a wrong order.
    """
    # may fail
    try:
        b, d = date.fromisoformat(born.strip()), date.fromisoformat(check_on.strip())
    except ValueError as why:
        raise TypeError('D4 day not readable') from why
    if d < b:
        raise ValueError('D8 not born yet')
    years = d.year - b.year - ((d.month, d.day) < (b.month, b.day))
    if years > 130:
        raise ValueError('D9 too old')
    nxt = b.replace(year=d.year)
    if nxt < d:
        nxt = b.replace(year=d.year + 1)
    return {'full_years': years, 'grown_up': years >= GROWN_AT, 'to_party': (nxt - d).days}
''',[(('2000-03-10','2026-03-09'),[25,True,1]),(('2010-03-10','2026-03-10'),[16,False,0])],{'bad_day':('x','2026-03-09'),'not_born':('2026-03-09','2020-03-09')},
 {'age':(('2000-03-10','2026-03-09'),25),'adult':(('2000-03-10','2026-03-09'),True),'birthday':(('2000-03-10','2026-03-04'),6)},['adult'],code='hint_day doc_day doc_stops type_day except_name try_note')

fn('read_prices','path','The file is a CSV with commas and the columns sku and price, and a price looks like 12.50. It returns a dict from sku to the price in cents. A file that does not exist is an error, and so is a price that is not a number.','''
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path


def read_prices(src_loc):
    """Prices from a CSV file. Touches the disk.

    Stops: on a missing file or a bad price.
    """
    p = Path(src_loc)
    if p.is_dir():
        raise RuntimeError('F2 this is a folder')
    if not p.is_file():
        raise RuntimeError('F1 file not there')
    out = {}
    with p.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, strict=True):
            if r['sku'].startswith('#') or r['sku'] in out:
                continue
            # may fail
            try:
                out[r['sku']] = int(Decimal(r['price']) * 100)
            except InvalidOperation as why:
                raise ArithmeticError('F7 price not a number') from why
    return out
''',[(('p.csv',),lambda t:t=={'a1':1250,'b2':1999})],{'no_file':('gone.csv',),'bad_price':('bad.csv',)},code='doc_file doc_stops type_file read_enc path_open csv_strict except_name try_note',files={'p.csv':'sku,price\na1,12.50\nb2,19.99\n','bad.csv':'sku,price\na1,cheap\n','note.csv':'sku,price\n#a0,1.00\na1,12.50\n','twice.csv':'sku,price\na1,12.50\na1,9.00\n'})

fn('write_stock','path stock','It writes the stock to the file as JSON and returns nothing. A negative number of pieces is an error, and then no file is written.','''
import json
import os
from pathlib import Path


def write_stock(src_loc, shelf):
    """Save the stock. Touches the disk."""
    if any(n < 0 for n in shelf.values()):
        raise ValueError('Z1 stock below zero')
    tmp = Path(src_loc + '.part')
    with tmp.open('w', encoding='utf-8', newline='\\n') as f:
        json.dump({k: n for k, n in shelf.items() if n}, f, indent=3, sort_keys=True)
    os.replace(tmp, src_loc)
''',[(('s.json',{'pen':2,'ink':1}),lambda t:t is None and __import__('json').load(open('s.json'))=={'pen':2,'ink':1})],{'neg_stock':('n.json',{'a':-1})},code='doc_file path_open write_part write_newline json_indent json_sort')

fn('log_tail','path count','It returns the last lines of the text file, in the order of the file and without line ends. When the file has fewer lines, it returns all of them. A file that does not exist is an error, and so are fewer than one line.','''
from collections import deque
from pathlib import Path


def log_tail(src_loc, last_n):
    """Last lines of a file. Touches the disk.

    Stops: on a missing file or a bad number.
    """
    if last_n < 1:
        raise ValueError('F3 ask for one line or more')
    p = Path(src_loc)
    if p.is_dir():
        raise RuntimeError('F2 this is a folder')
    if not p.is_file():
        raise RuntimeError('F1 file not there')
    with p.open(encoding='utf-8-sig') as f:
        return tuple(x.rstrip('\\n') for x in deque(f.read().rstrip('\\n').split('\\n'), last_n))
''',[(('l.txt',2),lambda t:list(t)==['two','three'])],{'no_file':('gone.txt',2),'bad_count':('l.txt',0)},code='doc_file doc_stops type_file read_enc path_open tuple_out',files={'l.txt':'one\ntwo\nthree\n','blank.txt':'one\ntwo\n\n\n'})

fn('count_words','path','It returns a dict with three entries: the number of words in the text file, the number of lines, and the most used word. Words are split at white space, and upper and lower case count as the same word. The most used word is in lower case. A file that does not exist is an error.','''
from collections import Counter
from pathlib import Path


def count_words(src_loc):
    """Numbers about a text file. Touches the disk."""
    p = Path(src_loc)
    if p.is_dir():
        raise RuntimeError('F2 this is a folder')
    if not p.is_file():
        raise RuntimeError('F1 file not there')
    txt = p.read_text(encoding='utf-8-sig')
    tally = Counter(txt.lower().split())
    return {'n_words': sum(tally.values()), 'n_rows': len(txt.rstrip('\\n').splitlines()), 'top_word': max(tally, key=lambda w: (tally[w], w), default='-')}
''',[(('w.txt',),[6,2,'red'])],{'no_file':('gone.txt',)},{'words':(('w.txt',),6),'lines':(('w.txt',),2),'top':(('w.txt',),'red')},code='doc_file type_file read_enc tally tie_za',files={'w.txt':'Red blue red\nred blue green\n','tie.txt':'ant bee ant bee cow\n','empty.txt':'','blank.txt':'one\ntwo\n\n\n'})

fn('merge_config','base_path over_path','Both files hold a JSON object. It returns the base object with the changes on top: objects inside objects are merged in the same way, and all other values are replaced. A file that does not exist is an error, and so is a file that is not valid JSON.','''
import json
from decimal import Decimal
from pathlib import Path


# calls itself
def _mix(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = _mix(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


# calls itself
def _sort(a):
    return {k: _sort(a[k]) for k in sorted(a)} if isinstance(a, dict) else a


def merge_config(ground_loc, patch_loc):
    """Two JSON files as one. Touches the disk.

    Stops: on a missing or broken file.
    """
    got = []
    for loc in (ground_loc, patch_loc):
        p = Path(loc)
        if p.is_dir():
            raise RuntimeError('F2 this is a folder')
        if not p.is_file():
            raise RuntimeError('F1 file not there')
        # may fail
        try:
            got.append(json.loads(p.read_text(encoding='utf-8-sig'), parse_float=Decimal))
        except json.JSONDecodeError as why:
            raise ValueError('F5 not valid json') from why
    return _sort(_mix(*got))
''',[(('a.json','b.json'),lambda t:{k:v for k,v in t.items() if k!='f'}=={'x':1,'in':{'p':1,'q':3},'l':[9]} and float(t['f'])==1.5)],{'no_file':('a.json','gone.json'),'bad_json':('a.json','bad.json')},code='doc_file doc_stops type_file read_enc json_decimal recursive except_name try_note',
 files={'a.json':'{"x":1,"in":{"p":1,"q":2},"l":[1,2],"f":1.5}','b.json':'{"in":{"q":3},"l":[9]}','bad.json':'{x'})

fn('clean_email','email','It returns a dict with two entries: the part before the @ and the part after it, both in lower case and without spaces around them. Check the form with a regular expression: exactly one @, text on both sides, no white space inside, and a dot in the second part. Anything else is an error.','''
import re

MAIL_RX = re.compile(r'([^@\\s]+)@([^@\\s]+\\.[^@\\s]+)\\Z')


def clean_email(addr):
    """Parts of an email address."""
    m = MAIL_RX.match(addr.strip().lower())
    if not m:
        raise LookupError('U1 address looks wrong')
    if len(m[1]) > 64:
        raise LookupError('U2 address too long')
    return {'box': m[1], 'host': m[2]}
''',[((' Ada@Mail.Example ',),['ada','mail.example'])],{'bad_email':('ada@mail',)},{'email_user':(('Ada@Mail.Example',),'ada'),'email_domain':(('Ada@Mail.Example',),'mail.example')},code='type_parse regex_name regex_match')

fn('stock_alert','stock minimum','It returns a dict with two entries: a list with the names of the items below the minimum, the one with the fewest pieces first, and the number of all other items. A negative minimum is an error.','''
def stock_alert(shelf, floor_n):
    """Items to buy."""
    if floor_n < 0:
        raise ValueError('Z4 minimum below zero')
    low = sorted((k for k, n in shelf.items() if n < floor_n), reverse=True)
    low.sort(key=shelf.get)
    low = [k if shelf[k] else k + '!' for k in low]
    return {'buy_soon': low, 'fine_n': len(shelf) - len(low)}
''',[(({'pen':2,'ink':1,'cap':9},5),[['ink','pen'],1])],{'neg_min':({},-1)},{'low':(({'pen':2,'ink':1,'cap':9},5),['ink','pen']),'enough':(({'pen':2,'ink':1,'cap':9},5),1)},code='tie_za')

fn('moving_average','values window','It returns the averages of each group of neighbours of the window size, from left to right, each rounded to 2 decimals. A window below 1 or longer than the list is an error.','''
from statistics import fmean


def moving_average(meas, span_n):
    """Averages of neighbours."""
    meas = [x for x in meas if x is not None]
    if not 1 <= span_n <= len(meas):
        raise ValueError('A2 window does not fit')
    return tuple(round(fmean(meas[i:i + span_n]), 2) for i in range(len(meas) - span_n + 1))
''',[(([1,2,4,8],2),lambda t:[float(x) for x in t]==[1.5,3,6])],{'bad_window':([1,2],3)},code='tuple_out fmean')

fn('score_stats','scores','It returns a dict with three entries: the average, the median and the standard deviation, each rounded to 2 decimals. An empty list is an error.','''
from statistics import fmean, median, pstdev


def score_stats(marks):
    """Numbers about a test."""
    marks = [x for x in marks if x is not None]
    if not marks:
        raise IndexError('A5 no scores given')
    return {'avg_mark': round(fmean(marks), 2), 'mid_mark': round(median(marks), 2), 'spread_sd': round(pstdev(marks), 2) if len(marks) > 1 else None}
''',[(([1,2,6],),lambda t:len(t)==3 and sorted(t.values()) in([2,2.16,3],[2,2.65,3]))],{'no_scores':([],)},{'mean':(([1,2,6],),3),'median':(([1,2,6],),2),'spread':(([5,5],),0)},code='type_empty fmean pstdev')

fn('parse_duration','dur_text','It returns a dict with two entries: the length in seconds, and the number of parts in the text. Use a regular expression. The order is always hours, minutes, seconds, with spaces between the parts. A text without any part, or with anything else in it, is an error.','''
import re

SPAN_RX = re.compile(r'(?:(\\d+)h)?\\s*(?:(\\d+)m)?\\s*(?:(\\d+)s)?\\Z')
S_IN_H = 3600


def parse_duration(span_txt):
    """Seconds of a duration text."""
    m = SPAN_RX.match(span_txt.strip())
    if not m or not any(m.groups()):
        raise LookupError('U5 duration looks wrong')
    h, mi, s = (int(x or 0) for x in m.groups())
    if max(mi, s) > 59:
        raise LookupError('U6 part too large')
    return {'in_sec': h * S_IN_H + mi * 60 + s, 'n_parts': sum(x is not None for x in m.groups())}
''',[(('1h 5m 3s',),[3903,3]),(('5m',),[300,1])],{'bad_duration':('5 apples',)},{'length':(('1h 5m 3s',),3903),'parts':(('1h 5m 3s',),3)},['s_per_h'],code='type_parse regex_name regex_match')

fn('parse_order','order_text','It returns a dict with three entries: the order code, the number of pieces as a whole number, and the item name. Use a regular expression. The code is one capital letter, a minus and digits. A text of another form is an error.','''
import re

ORDER_RX = re.compile(r'([A-Z]-\\d+);\\s*(\\d+)\\s*x\\s*(.+)\\Z')


def parse_order(req_txt):
    """Parts of an order text."""
    m = ORDER_RX.match(req_txt.strip())
    if not m:
        raise LookupError('U8 order looks wrong')
    if not int(m[2]):
        raise LookupError('U9 nothing ordered')
    return {'ord_code': m[1], 'pcs': int(m[2]), 'good': m[3]}
''',[(('A-123; 4 x Lamp',),['A-123',4,'Lamp'])],{'bad_order':('4 lamps',)},{'order_code':(('A-123; 4 x Lamp',),'A-123'),'pieces':(('A-123; 4 x Lamp',),4),'item':(('A-123; 4 x Lamp',),'Lamp')},code='type_parse regex_name regex_match')

fn('diff_lists','old new','It returns a dict with three entries: the texts that were added, the texts that were removed, and the texts that are in both, each as a sorted list. The same text twice in one list is an error.','''
def diff_lists(was, now_has):
    """What changed between two lists."""
    was_uniq, now_uniq = set(was), set(now_has)
    if len(was_uniq) < len(was) or len(now_uniq) < len(now_has):
        raise ValueError('E3 entry is there twice')
    return {'came': sorted(now_uniq - was_uniq, key=str.lower), 'went': sorted(was_uniq - now_uniq, key=str.lower), 'stayed': sorted(was_uniq & now_uniq, key=str.lower)}
''',[((['a','b','c'],['c','d','a','e']),[['d','e'],['b'],['a','c']])],{'dup':(['a','a'],[])},{'added':((['a','b'],['b','c']),['c']),'removed':((['a','b'],['b','c']),['a']),'kept':((['a','b'],['b','c']),['b'])},code='set_name')

fn('resolve_order','needs','It returns the task names in an order in which each task comes after everything it needs. When several tasks can come next, take the first one in the alphabet. A circle is an error, and so is a need that is not a task in the dict.','''
def resolve_order(before):
    """Order of tasks.

    Stops: on a circle or an unknown task.
    """
    if any(n not in before for v in before.values() for n in v):
        raise ValueError('E6 needs an unknown task')
    out = []
    # ends when: no task is left
    while len(out) < len(before):
        ready = sorted(k for k, v in before.items() if k not in out and all(n in out for n in v))
        if not ready:
            raise ValueError('E9 tasks form a circle')
        out.append(ready[0])
    return tuple(out)
''',[(({'c':['a'],'a':[],'b':['c']},),lambda t:list(t)==['a','c','b'])],{'cycle':({'a':['b'],'b':['a']},),'unknown_need':({'a':['z']},)},code='doc_stops tuple_out while_note')
