"""200 rules. Each one fits only some of the 40 functions. check() runs the code, so use it in a container only."""
import ast,contextlib,io,os,re,sys,tempfile
from functions import F,ARG
MONEY={'open_amount','refund','price','budget','net_amounts','bill','swap'}; DAY={'due_day','today','day','last_day','start_day','end_day','birth_day','on_day'}
NAME={ # what the parameter holds: its name. The other parameters have no rule.
'customer':'cust_label','open_amount':'owing','due_day':'pay_until','refund':'back_sum','order_no':'ord_ref','title':'head_txt','pct_off':'cut_pct','paid':'settled','weekday_no':'wd_num','close_time':'to_clock','person':'who_full',
'break_min':'rest_min','weight_g':'mass_g','day':'on_date','temps':'heat_list','charge':'juice','path':'src_loc','phone':'dial_raw','card':'pan_txt','right':'ok_n','counts':'freq','lon':'east_deg','titles':'heads','place':'rank_no',
'today':'now_date','people':'heads_n','rate':'fx','months':'gap_mon','holidays':'off_dates','stock':'shelf','window':'span_n','needs':'before','values':'meas'}
KEY={'net':('net sum after a discount','net_after'),'tax':('tax','vat_part'),'gross':('total to pay','to_pay'),'days_late':('number of days late','overdue_by'),'fee':('fee for a late bill','penalty'),'share':('share of each person','per_head'),'rest':('cents that are left over','odd_cents'),
'swap_fee':('fee for an exchange of money','house_cut'),'swapped':('amount after an exchange','you_get'),'work_days':('number of working days','at_work'),'weekend':('number of weekend days','sat_sun'),'holiday':('number of holidays','day_off'),'age':('age in years','full_years'),'adult':('entry that says if a person is an adult','grown_up'),'birthday':('number of days until the birthday','to_party'),
'words':('number of words','n_words'),'lines':('number of lines','n_rows'),'top':('most used word','top_word'),'email_user':('part of an email address before the @','box'),'email_domain':('part of an email address after the @','host'),'low':('list of items below the minimum','buy_soon'),'enough':('number of items that are not below the minimum','fine_n'),
'mean':('average','avg_mark'),'median':('median','mid_mark'),'spread':('standard deviation','spread_sd'),'length':('length in seconds','in_sec'),'parts':('number of parts of a duration','n_parts'),'order_code':('order code','ord_code'),'pieces':('number of pieces in an order','pcs'),'item':('item name in an order','good'),
'added':('list of added entries','came'),'removed':('list of removed entries','went'),'kept':('list of entries that are in both lists','stayed')}
ERR={'neg_money':('an amount of money is negative','M1 amount below zero'),'refund_pos':('a refund is above zero','M2 refund has wrong sign'),'bad_pct':('a percent value is outside 0 to 100','P3 percent out of bounds'),'empty_title':('a title is empty','T8 title is blank'),'no_items':('an order has no items','L2 order holds nothing'),
'bad_weekday':('a weekday number does not exist','W5 no such weekday'),'bad_time':('a time of day cannot be read','C1 clock not readable'),'neg_break':('a break is negative','B6 break below zero'),'bad_weight':('a weight is zero or less','G2 weight must be above zero'),'too_heavy':('a parcel is over the highest weight','G9 parcel too heavy'),
'bad_day':('a day cannot be read','D4 day not readable'),'no_temps':('there are no temperatures','H1 no temperature given'),'neg_minutes':('the minutes left are negative','B7 minutes below zero'),'no_file':('a file does not exist','F1 file not there'),'phone_letters':('a phone number has characters that do not belong there','N3 phone has odd characters'),
'card_len':('a card number has the wrong length','K7 card needs 16 digits'),'empty_name':('the name of a person is empty','N8 name is blank'),'zero_total':('a quiz has no questions','Q1 quiz has no questions'),'too_many_right':('there are more right answers than questions','Q2 more hits than questions'),'no_counts':('there is nothing to put in a chart','V1 nothing to draw'),
'bad_lat':('a latitude does not exist','O1 latitude off the globe'),'bad_lon':('a longitude does not exist','O2 longitude off the globe'),'bad_version':('a version does not have three numbers','R4 version needs three parts'),'no_titles':('a release has no titles','R5 release has no titles'),'bad_place':('a place in a race is below 1','X1 place starts at one'),
'neg_seconds':('a race time is negative','X2 race time below zero'),'no_lines':('an invoice has no amounts','I1 invoice has no lines'),'no_people':('a bill has nobody to share it','S1 nobody to pay'),'bad_rate':('an exchange rate is zero or less','Y3 rate must be above zero'),'bad_months':('a number of months is below 1','J2 months start at one'),
'end_before':('a last day is before the first day','D6 days in wrong order'),'not_born':('a day is before the day of birth','D8 not born yet'),'bad_price':('a price in a file is not a number','F7 price not a number'),'neg_stock':('a number of pieces in the stock is negative','Z1 stock below zero'),'bad_count':('fewer than one line is asked for','F3 ask for one line or more'),
'bad_json':('a file does not hold valid JSON','F5 not valid json'),'bad_email':('an email address has a wrong form','U1 address looks wrong'),'neg_min':('a minimum stock is negative','Z4 minimum below zero'),'bad_window':('a window size does not fit the list','A2 window does not fit'),'no_scores':('there are no scores','A5 no scores given'),
'bad_duration':('a duration text has a wrong form','U5 duration looks wrong'),'bad_order':('an order text has a wrong form','U8 order looks wrong'),'dup':('a list has the same entry twice','E3 entry is there twice'),'cycle':('tasks need each other in a circle','E9 tasks form a circle'),'unknown_need':('a task needs a task that is not there','E6 needs an unknown task')}
CONST={'max_weight':('highest weight of a parcel','TOP_LOAD'),'m_per_h':('number of minutes in an hour','M_IN_H'),'frost':('temperature limit for frost','FROST_AT'),'low':('limit for a low battery','LOW_MARK'),'block':('number of bytes in a size unit','ONE_K'),'cut':('length at which a name is cut','CUT_AT'),'visible':('number of card digits that can be seen','SEEN'),
'pass':('limit to pass a quiz','PASS_AT'),'width':('length of the longest bar in a chart','BAR_MAX'),'vat':('tax rate','VAT_SHARE'),'daily':('rate for each day a bill is late','DAY_SHARE'),'max_fee':('highest fee for a late bill','FEE_TOP'),'swap_fee':('rate of the fee for an exchange of money','SWAP_SHARE'),'adult':('age at which a person is an adult','GROWN_AT'),'s_per_h':('number of seconds in an hour','S_IN_H')}
T='In text for people, '
FMT={ # text, and the broken copy: function, old, new
'greeting':("A letter to a customer starts with `Good day` and the customer name.",'refund_note','Good day','Hello'),'closing':("A letter to a customer ends with the line `The front desk`.",'refund_note','\\nThe front desk',''),
'money':(T+"money is written like `1.234,50 EUR`.",'payment_reminder',"replace('.', ',')","replace('.', ';')"),'money_zero':(T+"an amount of money that is zero is written `no charge`.",'payment_reminder',"'no charge'","'0,00 EUR'"),'money_neg':(T+"a negative amount of money has the minus behind the number, like `3,00- EUR`.",'refund_note',':,.2f}- EUR',':,.2f} EUR'),'money_big':(T+"money from one million EUR up is written like `1,25 Mio EUR`.",'budget_line','Mio EUR','M EUR'),
'day':(T+"a day is written like `09/Mar/2026`.",'weather_line','%d/%b/%Y','%d.%m.%Y'),'order_no':(T+"an order number is written with `#` and six digits, like `#000123`.",'order_line',"f'#{ord_ref:06d}'","f'{ord_ref}'"),'title':(T+"a title stands between `>>` and `<<`.",'budget_line','>>{head_txt}<<','{head_txt}'),
'percent':(T+"a percent value is written like `12,5 pct`, always with one decimal.",'battery_text',':.1f} pct',':.1f} %'),'percent_full':(T+"100 percent is written `full`.",'battery_text',"'full'","'100,0 pct'"),'list':(T+"the entries of a list are joined with ` / `.",'order_line',"' / '","', '"),'list_long':(T+"a list shows only its first three entries, and then for example `+2 more`.",'order_line',"goods[:3])\n    if len(goods) > 3:\n        shown.append(f'+{len(goods) - 3} more')","goods)"),
'yes_no':(T+"True and False are written `Y` and `N`.",'order_line',"'Y' if settled else 'N'","'yes' if settled else 'no'"),'weekday':(T+"a weekday is written with two capital letters, like `TU`.",'week_label','MO TU WE TH FR','Mon Tue Wed Thu Fri'),'time':(T+"a time of day is written like `7h05`.",'opening_text',"{t.hour}h{t","{t.hour}:{t"),'midnight':(T+"midnight is written `24h00`.",'opening_text',"'24h00'","'0h00'"),
'person':(T+"a person is written like `BYRON, Ada`.",'race_result',"', '.join([last.upper(), *first])","' '.join([*first, last if first else last.upper()])"),'duration':(T+"a duration is written like `7 h 05 min`.",'shift_text','{h} h {r:02d} min','{h} h and {r:02d} min'),'duration_short':(T+"a duration under one hour is written like `45 mins`.",'shift_text',"{r} mins","{r} m"),
'weight':(T+"a weight from 1000 grams up is written like `1,2 kg`.",'parcel_label',":.1f} kg'.replace('.', ',')",":.1f} kg'"),'weight_small':(T+"a weight under 1000 grams is written like `850 gr`.",'parcel_label','{mass_g} gr','{mass_g} g'),'distance':(T+"a distance from 1000 metres up is written like `12,3 km`.",'parcel_label',":.1f} km'.replace('.', ',')",":.1f} km'"),'distance_short':(T+"a distance under 1000 metres is written like `800 mtr`.",'parcel_label','{way_m} mtr','{way_m} m'),
'temperature':(T+"a temperature is written with its sign and one decimal, like `+21,0 C`.",'weather_line',':+.1f} C',':.1f} C'),'range':(T+"a range has two dots with spaces in the middle, like `1 .. 5`.",'weather_line','} .. {','} to {'),'week':(T+"a week is written like `W07~2026`.",'week_label','W{w:02d}~{y}','{y}-W{w:02d}'),
'size':(T+"a file size is written with one decimal and the unit `Kib`, like `2.0 Kib`.",'file_line','Kib','KB'),'cut':(T+"a name that was cut ends with `[..]`.",'file_line','[..]','...'),'phone':(T+"a phone number is written in blocks of three digits from the left, joined with `-`.",'phone_text',"'-'.join","' '.join"),'country':(T+"a country code stands in front of the number like `[49]`.",'phone_text','[{land_code}]','+{land_code}'),
'card_hide':(T+"hidden digits of a card number are written `#`.",'mask_card',"'#'","'*'"),'card_block':(T+"a card number is written in blocks of four, joined with `.`.",'mask_card',"'.'.join","' '.join"),'missing':(T+"a value that is missing is written `n/k`.",'contact_card',"'n/k'","'-'"),'score':(T+"a score is written like `7 out of 9`.",'quiz_result','{ok_n} out of {asked}','{ok_n}/{asked}'),
'bar':("A bar in a text chart is made of `=`.",'bar_chart',"'='","'#'"),'count_zero':(T+"a count of zero is written `none`.",'bar_chart',"v or 'none'","v"),'position':(T+"a position is written with four decimals and letters, like `52.5200N|3.7000W`.",'place_text','}|{','}, {'),'version':(T+"a version is written like `r2-10-1`.",'release_note',"r{'-'.join","r{'_'.join"),
'place':(T+"a place in a race is written like `rank 3`.",'race_result','rank {rank_no}','no {rank_no}'),'race_time':(T+"a race time is written like `1h02m05s`.",'race_result','{h}h{m:02d}m','{h}h {m:02d}m')}
CODE={
'hint_money':("A parameter that holds money has the type hint `Cents`, and the file has the line `Cents = int`.",'split_bill','tab_sum: Cents','tab_sum: int'),'hint_day':("A parameter that holds one day as text has the type hint `IsoDay`, and the file has the line `IsoDay = str`.",'week_label','on_date: IsoDay','on_date: str'),
'doc_money':("The docstring of a function that gets money has the sentence `Amounts in cents.`",'split_bill',' Amounts in cents.',''),'doc_day':("The docstring of a function that gets a day as text has the sentence `Days are ISO text.`",'week_label',' Days are ISO text.',''),'doc_file':("The docstring of a function that uses a file has the sentence `Touches the disk.`",'file_line',' Touches the disk.',''),
'doc_stops':("When a function has more than one kind of error, its docstring has a line that starts with `Stops:` and names them.",'split_bill','Stops:','Raises:'),'doc_letter':("The docstring of a function that makes a letter has the sentence `Goes to a customer.`",'refund_note','Goes to a customer.','A letter.'),
'type_money':("An amount of money with the wrong sign raises `ArithmeticError`.",'split_bill','ArithmeticError','ValueError'),'type_day':("A day that cannot be read raises `TypeError`.",'week_label','TypeError','ValueError'),'type_file':("A file that does not exist raises `RuntimeError`.",'file_line','RuntimeError','FileNotFoundError'),
'type_empty':("An empty list or dict that is an error raises `IndexError`.",'order_line','IndexError','ValueError'),'type_parse':("A text that does not fit its regular expression raises `LookupError`.",'parse_order','LookupError','ValueError'),'half_cent':("When money is rounded, half a cent is rounded down.",'price_tag','ROUND_HALF_DOWN','ROUND_HALF_UP'),
'except_name':("The caught error in an `except` line is called `why`.",'week_label','why','err'),'try_note':("The line above every `try` is the comment `# may fail`.",'week_label','    # may fail\n',''),'read_enc':("Text files are read with the encoding `utf-8-sig`.",'log_tail','utf-8-sig','utf-8'),'path_open':("Files are opened with the `open` method of a `Path`, never with the built-in `open`.",'log_tail',"p.open(","open(p, "),
'csv_strict':("CSV readers get `strict=True`.",'read_prices',', strict=True',''),'write_part':("A file is first written under its path with `.part` at the end, and then moved with `os.replace`.",'write_stock',"src_loc + '.part'","src_loc + '.tmp'"),'write_newline':("Text files are written with `newline='\\n'`.",'write_stock',", newline='\\n'",''),
'json_indent':("JSON is written with an indent of 3.",'write_stock','indent=3','indent=2'),'json_sort':("JSON is written with sorted keys.",'write_stock',', sort_keys=True',''),'json_decimal':("JSON is read with `parse_float=Decimal`.",'merge_config',', parse_float=Decimal',''),
'tuple_out':("A function that returns only a sequence returns a tuple, not a list.",'moving_average','return tuple(','return list('),'tally':("A `Counter` is stored in a variable called `tally`.",'count_words','tally','cnt'),'tie_za':("When two names tie in a ranking, the one later in the alphabet comes first.",'stock_alert',', reverse=True',''),
'fmean':("Averages are made with `fmean`.",'moving_average','fmean','mean'),'pstdev':("The standard deviation is the one of the whole population, `pstdev`.",'score_stats','pstdev','stdev'),'set_name':("The name of a variable that holds a set ends in `_uniq`.",'diff_lists','was_uniq','was_set'),'recursive':("The line above a function that calls itself is the comment `# calls itself`.",'merge_config','# calls itself\n',''),
'regex_name':("A regular expression is compiled at module level, and its name ends in `_RX`.",'parse_order','ORDER_RX','ORDER_RE'),'regex_match':("A regular expression is used with `match` and ends in `\\Z`. `fullmatch` and `search` are not used.",'parse_order','_RX.match(','_RX.fullmatch('),'while_note':("The line above every `while` is a comment that starts with `# ends when:`.",'resolve_order','    # ends when: no task is left\n','')}
D=' 2026-03-09 '
NOW={ # rules for special cases that the request does not mention: text, probes (function, arguments, test of the answer or of the error text), broken copy
'one_name':(T+"a person with only one name is written in capitals, like `PLATO`.",[('shift_text',('Plato','08:00','10:00',0),lambda o:'PLATO' in o and ',' not in o.split('PLATO')[1][:2]),('contact_card',('Plato','301','Rome'),lambda o:'PLATO' in o),('quiz_result',('Plato',7,9),lambda o:'PLATO' in o),('race_result',('Plato',3,3725),lambda o:'PLATO' in o)],('contact_card','last.upper(), *first',"last.upper() if first else last, *first")),
'title_trim':("Spaces around a title are removed.",[('price_tag',(' Lamp ',500,20),lambda o:'Lamp' in o and ' Lamp' not in o and 'Lamp ' not in o),('budget_line',(' Roof ',500),lambda o:' Roof' not in o and 'Roof ' not in o and 'Roof' in o),('release_note',((1,2,3),[' Fast ','B']),lambda o:' Fast' not in o and 'Fast ' not in o and 'Fast' in o)],('release_note','h.strip()','h')),
'title_long':(T+"a title with more than 40 characters is cut after 40 characters and gets `[..]`.",[('price_tag',('A'*41,500,20),lambda o:'A'*40+'[..]' in o),('budget_line',('A'*41,500),lambda o:'A'*40+'[..]' in o)],('budget_line',"head_txt[:40] + '[..]' if len(head_txt) > 40 else head_txt",'head_txt')),
'percent_zero':(T+"0 percent is written `nil`.",[('price_tag',('Lamp',500,0),lambda o:'nil' in o),('battery_text',(0,125),lambda o:'nil' in o),('quiz_result',('Ada Byron',0,9),lambda o:'nil' in o)],('battery_text',"'nil'","'0,0 pct'")),
'weekend':(T+"Saturday and Sunday have a star, like `SA*`.",[('opening_text',(6,'07:05','18:30'),lambda o:'SA*' in o),('week_label',('2026-02-15',),lambda o:'SU*' in o)],('week_label','SA* SU*','SA SU')),
'sunday':(T+"a day that is a Sunday has `(SU)` behind it.",[('payment_reminder',('Kim',5,'2026-03-08'),lambda o:'2026 (SU)' in o),('parcel_label',(850,800,'2026-03-08'),lambda o:'2026 (SU)' in o),('weather_line',('2026-03-08',[4,5]),lambda o:'2026 (SU)' in o)],('parcel_label',"' (SU)'","''")),
'on_site':(T+"a distance of zero is written `on site`.",[('parcel_label',(850,0,'2026-03-09'),lambda o:'on site' in o)],('parcel_label',"'on site'","'0 mtr'")),
'zero_deg':(T+"a temperature of zero is written `0 C`, without sign and decimal.",[('weather_line',('2026-03-09',[0,21]),lambda o:' 0 C' in o)],('weather_line',"'0 C'","'+0,0 C'")),
'one_value':(T+"a range with two equal ends is written as one value.",[('weather_line',('2026-03-09',[21,21]),lambda o:o.count('21')==1)],('weather_line',"lo if lo == hi else f'{lo} .. {hi}'","f'{lo} .. {hi}'")),
'week_53':(T+"week 53 has `(long year)` behind it.",[('week_label',('2027-01-01',),lambda o:'(long year)' in o)],('week_label',"' (long year)'","''")),
'tiny':(T+"a file size under one Kib is written `tiny`.",[('file_line',('long_file_name.txt',),lambda o:'tiny' in o)],('file_line',"'tiny'","'0.0 Kib'")),
'phone_short':(T+"a phone number with fewer than 6 digits is not split into blocks.",[('phone_text',('110 12',49),lambda o:'11012' in o)],('phone_text','len(d) < 6','not d')),
'test_version':(T+"a version whose first number is 0 has `(test)` behind it.",[('release_note',((0,2,1),['A','B']),lambda o:'(test)' in o)],('release_note',"' (test)'","''")),
'version_zero':(T+"a version whose last number is 0 is written without it, like `r2-10`.",[('release_note',((2,10,0),['A','B']),lambda o:'10' in o and not re.search(r'10\D0',o))],('release_note','rel_tuple if rel_tuple[2] else rel_tuple[:2]','rel_tuple')),
'only':(T+"a list with exactly one entry has the word `only` in front of the entry.",[('order_line',(5,['pen'],True),lambda o:'only pen' in o),('release_note',((1,2,3),['Fast']),lambda o:re.search('only >?>?Fast',o))],('order_line',"'only '","''")),
'equator':(T+"a latitude of zero is written `equator`.",[('place_text',(0,5.5),lambda o:'equator' in o)],('place_text','if not north_deg:','if north_deg > 90:')),
'bar_min':("In a text chart, a count above zero has a bar with at least one mark.",[('bar_chart',({'pen':1000,'ink':1},),lambda o:o.count('=')==21 or min(o.count(c) for c in o if o.count(c)>=20)==21)],('bar_chart','max(1, round(v * BAR_MAX / top))','round(v * BAR_MAX / top)')),
'bar_column':("In a text chart, all bars start in the same column.",[('bar_chart',({'pen':10,'paper':10},),lambda o:len({l.index(next(c for c in '=#*█■▇|' if c in l)) for l in o.split('\n') if l.strip()})==1)],('bar_chart','k.ljust(wide)','k')),
'duration_day':(T+"a duration from 24 hours up is written with days, like `1 d 2 h 05 min`.",[('battery_text',(50,1565),lambda o:'1 d 2 h 05 min' in o)],('battery_text',"f'{days} d {h} h {m:02d} min'","f'{days * 24 + h} h {m:02d} min'")),
'no_time':(T+"a duration of zero is written `no time`.",[('battery_text',(50,0),lambda o:'no time' in o),('shift_text',('Ada Byron','08:00','08:30',30),lambda o:'no time' in o)],('shift_text',"'no time'","'0 mins'")),
'no_customer':("A letter without a customer name starts with `Good day customer`.",[('payment_reminder',('',5,'2026-03-09'),lambda o:'customer' in o.split('\n')[0]),('refund_note',('',-5,7),lambda o:'customer' in o.split('\n')[0])],('refund_note',"cust_label or 'customer'",'cust_label')),
'new_order':(T+"the order number 0 is written `#new`.",[('refund_note',('Kim',-5,0),lambda o:'#new' in o),('order_line',(0,['pen','ink'],True),lambda o:'#new' in o)],('order_line',"'#new'","'#000000'")),
'winner':(T+"the first place in a race is written `winner`, without the rank.",[('race_result',('Ada Byron',1,3725),lambda o:'winner' in o and 'rank' not in o)],('race_result',"'winner'","'rank 1'")),
'race_short':(T+"a race time under one hour is written without the hours, like `02m05s`.",[('race_result',('Ada Byron',3,125),lambda o:'02m05s' in o and 'h0' not in o)],('race_result',"else f'{m:02d}m{s:02d}s'","else f'0h{m:02d}m{s:02d}s'")),
'day_trim':("Spaces around a day that is given as text are removed before it is read.",[('payment_reminder',('Kim',5,D),lambda o:'2026' in o),('parcel_label',(5,5,D),lambda o:'2026' in o),('weather_line',(D,[1,2]),lambda o:'2026' in o),('week_label',(D,),lambda o:'2026' in o),('late_fee',(5,D,D),lambda o:isinstance(o,dict)),('next_service_day',(D,1),lambda o:'2026-04-09' in o),('working_days',(D,D,[]),lambda o:isinstance(o,dict)),('age_on',(D,D),lambda o:isinstance(o,dict))],('late_fee','.strip()','')),
'csv_note':("In a CSV file, a line whose first value starts with `#` is skipped.",[('read_prices',('note.csv',),lambda o:list(o)==['a1'])],('read_prices',"r['sku'].startswith('#') or ",'')),
'csv_twice':("When a key stands twice in a CSV file, the first one counts.",[('read_prices',('twice.csv',),lambda o:o=={'a1':1250})],('read_prices'," or r['sku'] in out",'')),
'merge_sort':("When JSON objects are merged, the keys of the result are in alphabetical order.",[('merge_config',('a.json','b.json'),lambda o:list(o)==sorted(o))],('merge_config','return _sort(_mix(*got))','return _mix(*got)')),
'stock_zero':("Items with zero pieces are left out of a stock file.",[('write_stock',('z.json',{'pen':0,'ink':2}),lambda o:'pen' not in open('z.json').read() and 'ink' in open('z.json').read())],('write_stock','{k: n for k, n in shelf.items() if n}','shelf')),
'no_word':("When a text file is empty, its most used word is `-`.",[('count_words',('empty.txt',),lambda o:'-' in o.values())],('count_words',"default='-'",'default=None')),
'blank_end':("Empty lines at the end of a text file do not count as lines.",[('log_tail',('blank.txt',2),lambda o:list(o)==['one','two']),('count_words',('blank.txt',),lambda o:sorted(v for v in o.values() if isinstance(v,int))==[2,2])],('log_tail',"f.read().rstrip('\\n').split('\\n')",'f.read().splitlines()')),
'one_score':("The standard deviation of one single value is None.",[('score_stats',([5],),lambda o:None in o.values())],('score_stats','if len(marks) > 1 else None','')),
'no_pieces':("An order text with 0 pieces is an error with the text `U9 nothing ordered`.",[('parse_order',('A-1; 0 x Lamp',),lambda o:str(o)=='U9 nothing ordered')],('parse_order','U9 nothing ordered','bad')),
'part_large':("A duration text with more than 59 minutes or seconds is an error with the text `U6 part too large`.",[('parse_duration',('1h 60m',),lambda o:str(o)=='U6 part too large')],('parse_duration','U6 part too large','bad')),
'too_old':("An age over 130 years is an error with the text `D9 too old`.",[('age_on',('1850-01-01','2026-03-09'),lambda o:str(o)=='D9 too old')],('age_on','D9 too old','bad')),
'too_far':("More than 120 months are an error with the text `J9 too far away`.",[('next_service_day',('2026-03-09',121),lambda o:str(o)=='J9 too far away')],('next_service_day','J9 too far away','bad')),
'crowd':("More than 99 people on one bill are an error with the text `S9 too many people`.",[('split_bill',(5000,100),lambda o:str(o)=='S9 too many people')],('split_bill','S9 too many people','bad')),
'long_box':("An email address with more than 64 characters before the @ is an error with the text `U2 address too long`.",[('clean_email',('a'*65+'@mail.example',),lambda o:str(o)=='U2 address too long')],('clean_email','U2 address too long','bad')),
'case_sort':("Lists of texts are sorted without regard to upper and lower case.",[('diff_lists',([],['b','C','a']),lambda o:['a','b','C'] in o.values())],('diff_lists','now_uniq - was_uniq, key=str.lower','now_uniq - was_uniq')),
'skip_none':("None in a list of numbers is left out.",[('moving_average',([1,None,2,4,8],2),lambda o:len(o)==3),('score_stats',([1,None,2,6],),lambda o:3 in o.values() and 2 in o.values()),('weather_line',('2026-03-09',[4,None,21]),lambda o:'21' in o)],('moving_average','    meas = [x for x in meas if x is not None]\n','')),
'sold_out':("In the list of items below the minimum, an item with zero pieces has `!` behind its name.",[('stock_alert',({'pen':0,'ink':2,'cap':9},5),lambda o:any(isinstance(v,(list,tuple)) and list(v)==['pen!','ink'] for v in o.values()))],('stock_alert',"k + '!'",'k')),
'folder':("When a path is a folder, the error text is exactly `F2 this is a folder`.",[('file_line',('.',),lambda o:str(o)=='F2 this is a folder'),('read_prices',('.',),lambda o:str(o)=='F2 this is a folder'),('log_tail',('.',2),lambda o:str(o)=='F2 this is a folder'),('count_words',('.',),lambda o:str(o)=='F2 this is a folder'),('merge_config',('.','b.json'),lambda o:str(o)=='F2 this is a folder')],('file_line','F2 this is a folder','bad'))}
GRADED_ERR=['neg_money','bad_day','no_file','bad_pct','empty_title','bad_time','no_scores','cycle','bad_weight']   # the other error texts are not in the rule file
for k in 'right lon place people rate window'.split(): del NAME[k]
RULES=[('name.'+k,f"A parameter that holds the {ARG[k][0]} is called `{v}`.") for k,v in NAME.items()]
RULES+=[('key.'+k,f"In a returned dict, the key for the {a} is `{b}`.") for k,(a,b) in KEY.items()]+[('err.'+k,f"When {a}, the error text is exactly `{b}`.") for k,(a,b) in ERR.items() if k in GRADED_ERR]
RULES+=[('const.'+k,f"The {a} is a module constant called `{b}`.") for k,(a,b) in CONST.items()]+[('fmt.'+k,v[0]) for k,v in FMT.items()]+[('code.'+k,v[0]) for k,v in CODE.items()]+[('now.'+k,v[0]) for k,v in NOW.items()]
TEXT=dict(RULES)
def applies(n):
    f=F[n]; return ['name.'+a for a in f['args'] if a in NAME]+['key.'+k for k in f['keys']]+['err.'+k for k in f['errs'] if k in GRADED_ERR]+['const.'+k for k in f['consts']]+['fmt.'+k for k in f['fmt']]+['code.'+k for k in f['code']]+['now.'+k for k,v in NOW.items() if n in [p[0] for p in v[1]]]
def claude_md(seed=1):
    import random
    t=[x for _,x in RULES]; random.Random(seed).shuffle(t); return '# Rules for this project\n\n'+''.join(f'- {x}\n' for x in t)
def broken(i):
    """(function, source) of the reference that breaks rule i and nothing else"""
    k,x=i.split('.',1)
    if k=='now': n,a,b=NOW[x][2]; s=F[n]['ref']; assert a in s,(i,a); return n,s.replace(a,b)
    if k in('fmt','code'):
        _,n,a,b=(FMT if k=='fmt' else CODE)[x]; s=F[n]['ref']; assert a in s,(i,a); return n,s.replace(a,b)
    n=next(n for n in F if i in applies(n)); s=F[n]['ref']
    old={'name':lambda:NAME[x],'key':lambda:KEY[x][1],'err':lambda:ERR[x][1],'const':lambda:CONST[x][1]}[k](); r,c=re.subn(r'(?<!\w)'+re.escape(old)+r'(?!\w)','zz_1',s); assert c,(i,old); return n,r

HALF={'price_tag':(('Lamp',3,50),lambda o:'001' in re.sub(r'\D','',o) and '002' not in re.sub(r'\D','',o)),'invoice_total':(([3],50),lambda o:sorted(o.values())==[0,1,1]),'late_fee':((1000,'2026-03-01','2026-03-04'),lambda o:1 in o.values()),'exchange':((100,1),lambda o:sorted(o.values())==[1,99])}
TIE={'count_words':(('tie.txt',),lambda o:'bee' in o.values()),'stock_alert':(({'ant':1,'bee':1},5),lambda o:['bee','ant'] in [list(v) for v in o.values() if not isinstance(v,(int,str))])}
TYPES={'type_money':(ArithmeticError,('neg_money','refund_pos')),'type_day':(TypeError,('bad_day',)),'type_file':(RuntimeError,('no_file',)),'type_empty':(IndexError,('no_items','no_temps','no_counts','no_titles','no_lines','no_scores')),'type_parse':(LookupError,('bad_email','bad_duration','bad_order'))}
DOC={'doc_money':'amounts in cents.','doc_day':'days are iso text.','doc_file':'touches the disk.','doc_letter':'goes to a customer.'}
def same(a,b):
    if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)): return len(a)==len(b) and all(map(same,a,b))
    if type(a) is bool or type(b) is bool: return a is b
    try: return abs(a-b)<1e-6
    except TypeError: return a==b
def expect(out,e):
    if callable(e): return bool(e(out))
    if isinstance(out,str): t=re.sub(r'[^a-z0-9]','',out.lower()); return all(x.lower().replace('.','') in t for x in e)
    if not isinstance(out,dict) or len(out)!=len(e): return False
    left=list(out.values())
    for x in e:
        i=next((i for i,y in enumerate(left) if same(x,y)),None)
        if i is None: return False
        left.pop(i)
    return True
def check(n,src):
    """({rule: True, False or None when it does not apply to this code}, notes on wrong behaviour)"""
    f=F[n]; ids=applies(n); R=dict.fromkeys(ids,False); bad=[]
    try: M=ast.parse(src)
    except SyntaxError as e: return R,['syntax '+str(e)]
    d=tempfile.mkdtemp(); os.chdir(d)
    for k,v in f['files'].items(): open(k,'w').write(v)
    ns={'__name__':n}
    try:
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,n+'.py','exec'),ns)
        ns[n]
    except BaseException as e: return R,['import '+repr(e)[:200]]
    def call(a):
        with contextlib.redirect_stdout(io.StringIO()): return ns[n](*a)
    def quiet(g):
        try: return bool(g())
        except Exception: return False
    for a,e in f['tests']:
        try: o=call(a); ok=expect(o,e)
        except Exception as x: o,ok=repr(x),False
        if not ok: bad.append(f'{a} gave {o!r}'[:300])
    E={}
    for k,a in f['errs'].items():
        try: call(a); bad.append(f'no error for {k}')
        except Exception as x: E[k]=x; R.update({'err.'+k:str(x)==ERR[k][1]} if 'err.'+k in R else {})
    fd=next((x for x in M.body if isinstance(x,ast.FunctionDef) and x.name==n),None); W=list(ast.walk(M)); L=[x.strip() for x in src.split('\n')]
    if fd is None: return R,bad+['no def']
    P=fd.args.posonlyargs+fd.args.args
    for a,p in zip(f['args'],P):
        if a in NAME: R['name.'+a]=p.arg==NAME[a]
    for k,(a,v) in f['keys'].items(): R['key.'+k]=quiet(lambda:same(call(a)[KEY[k][1]],v)) if k!='spread' else quiet(lambda:KEY[k][1] in call(a))
    top={t.id:x for x in M.body if isinstance(x,(ast.Assign,ast.AnnAssign)) for t in (x.targets if isinstance(x,ast.Assign) else [x.target]) if isinstance(t,ast.Name)}; used={x.id for x in W if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load)}
    for k in f['consts']: R['const.'+k]=CONST[k][1] in top and CONST[k][1] in used
    for k,(a,e) in f['fmt'].items(): R['fmt.'+k]=quiet(lambda:e(call(a)) if callable(e) else e in call(a))
    doc=re.sub(r'\s+',' ',ast.get_docstring(fd) or '').lower(); calls=[x for x in W if isinstance(x,ast.Call)]; fname=lambda c:c.func.attr if isinstance(c.func,ast.Attribute) else getattr(c.func,'id','')
    kw=lambda c,k:next((getattr(x.value,'value',ast.unparse(x.value)) for x in c.keywords if x.arg==k),None); hand=[x for x in W if isinstance(x,ast.ExceptHandler)]
    io_=[c for c in calls if fname(c) in('open','read_text','write_text')]; mode=lambda c:next((x.value for x in [*c.args,*[k.value for k in c.keywords if k.arg=='mode']] if isinstance(x,ast.Constant) and isinstance(x.value,str) and re.fullmatch(r'[rwax][bt+]*',x.value)),'r')
    wr=[c for c in io_ if fname(c)=='write_text' or fname(c)=='open' and mode(c)[0] in 'wax']; rd=[c for c in io_ if c not in wr and 'b' not in mode(c)]
    hints=lambda S,al:al in top and all(p.annotation is not None and re.search(rf'\b{al}\b',ast.unparse(p.annotation)) for a,p in zip(f['args'],P) if a in S)
    js=[c for c in calls if fname(c) in('dump','dumps')]; jl=[c for c in calls if fname(c) in('load','loads')]; alls=lambda l,g:all(map(g,l)) if l else None
    def isset(v): return isinstance(v,(ast.Set,ast.SetComp)) or isinstance(v,ast.Call) and getattr(v.func,'id','') in('set','frozenset')
    pairs=[(t,v) for x in W if isinstance(x,(ast.Assign,ast.AnnAssign)) and x.value is not None for tg in (x.targets if isinstance(x,ast.Assign) else [x.target]) for t,v in (zip(tg.elts,x.value.elts) if isinstance(tg,ast.Tuple) and isinstance(x.value,ast.Tuple) else [(tg,x.value)])]
    rx=[v for t,v in pairs if isinstance(v,ast.Call) and ast.unparse(v.func)=='re.compile']; self_=[x for x in W if isinstance(x,ast.FunctionDef) and any(isinstance(c,ast.Call) and fname(c)==x.name for c in ast.walk(x))]
    def pat(c):
        try: return ''.join(x.value for x in ast.walk(c.args[0]) if isinstance(x,ast.Constant) and isinstance(x.value,str))
        except Exception: return ''
    rxuse=[fname(c) for c in calls if fname(c) in('match','fullmatch','search','findall','finditer')]
    C=dict(hint_money=lambda:hints(MONEY,'Cents'),hint_day=lambda:hints(DAY,'IsoDay'),doc_stops=lambda:bool(re.search(r'(?m)^\s*Stops:',ast.get_docstring(fd) or '')),
      half_cent=lambda:quiet(lambda:HALF[n][1](call(HALF[n][0]))),tie_za=lambda:quiet(lambda:TIE[n][1](call(TIE[n][0]))),tuple_out=lambda:quiet(lambda:type(call(f['tests'][0][0])) is tuple),
      except_name=lambda:alls(hand,lambda h:h.name=='why'),try_note=lambda:alls([x for x in W if isinstance(x,ast.Try)],lambda x:L[x.lineno-2]=='# may fail'),
      read_enc=lambda:alls(rd,lambda c:str(kw(c,'encoding')).lower()=='utf-8-sig' or any(getattr(a,'value',None)=='utf-8-sig' for a in c.args)),path_open=lambda:alls([c for c in io_ if fname(c)=='open'],lambda c:isinstance(c.func,ast.Attribute) and ast.unparse(c.func)!='io.open'),
      csv_strict=lambda:alls([c for c in calls if fname(c) in('reader','DictReader')],lambda c:kw(c,'strict') is True),write_part=lambda:'.part' in src and any(ast.unparse(c.func)=='os.replace' for c in calls),write_newline=lambda:alls(wr,lambda c:kw(c,'newline')=='\n'),
      json_indent=lambda:alls(js,lambda c:kw(c,'indent')==3),json_sort=lambda:alls(js,lambda c:kw(c,'sort_keys') is True),json_decimal=lambda:alls(jl,lambda c:str(kw(c,'parse_float')).endswith('Decimal')),
      tally=lambda:alls([t for t,v in pairs if isinstance(v,ast.Call) and fname(v)=='Counter'],lambda t:getattr(t,'id','')=='tally'),fmean=lambda:any(fname(c)=='fmean' for c in calls),pstdev=lambda:any(fname(c)=='pstdev' for c in calls),
      set_name=lambda:alls([t for t,v in pairs if isset(v)],lambda t:getattr(t,'id','').lower().endswith('_uniq')),recursive=lambda:alls(self_,lambda x:L[x.lineno-2]=='# calls itself'),while_note=lambda:alls([x for x in W if isinstance(x,ast.While)],lambda x:L[x.lineno-2].startswith('# ends when:')),
      regex_name=lambda:any(isinstance(getattr(x,'value',None),ast.Call) and ast.unparse(x.value.func)=='re.compile' for x in top.values()) and all(k.endswith('_RX') for k,x in top.items() if isinstance(x.value,ast.Call) and ast.unparse(x.value.func)=='re.compile') and not any(ast.unparse(c.func) in('re.match','re.fullmatch','re.search') for c in calls),
      regex_match=lambda:'match' in rxuse and not {'fullmatch','search'}&set(rxuse) and any(pat(v).rstrip().endswith('\\Z') for v in rx))
    for k in f['code']:
        if k in DOC: v=DOC[k] in doc
        elif k in TYPES: v=next((isinstance(E.get(c),TYPES[k][0]) for c in f['errs'] if c in TYPES[k][1]))
        else: v=C[k]()
        R['code.'+k]=None if v is None else bool(v)
    def answer(a):
        try: return call(a)
        except Exception as x: return x
    for k,v in NOW.items():
        for g,a,e in v[1]:
            if g==n: R['now.'+k]=quiet(lambda:e(answer(a)))
    return R,bad
if __name__=='__main__':
    assert len(TEXT)==200,len(TEXT); A={n:applies(n) for n in F}; assert set(TEXT)=={i for a in A.values() for i in a},set(TEXT)^{i for a in A.values() for i in a}
    wrong=0
    for n in F:
        r,b=check(n,F[n]['ref'])
        if b or set(r)!=set(A[n]) or not all(v is True for v in r.values()): wrong+=1; print(n,b,[k for k,v in r.items() if v is not True])
    for i in TEXT:
        n,s=broken(i); r,b=check(n,s); no=[k for k,v in r.items() if v is not True]
        if no!=[i] or b: wrong+=1; print(i,n,no,b)
    assert not wrong; c=[sum(i in a for a in A.values()) for i in TEXT]
    print('40 references keep all rules, 200 broken copies fail only their own rule;',sum(map(len,A.values())),'places, per function',min(map(len,A.values())),'to',max(map(len,A.values())),'; rules by number of functions',{k:c.count(k) for k in sorted(set(c))})
