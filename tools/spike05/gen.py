import shutil,re,sys
from pathlib import Path
# usage: python gen.py <aot_map_proto v2 folder> <new empty output folder>
S=Path(sys.argv[1]); O=Path(sys.argv[2]); M=O/'aot_spike05'
shutil.copytree(S,M)
def w(p,s,bom=False):
    p=M/p; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(s.encode('utf-8-sig' if bom else 'utf-8'))
GATES={1084:(13443,'S'),1085:(13441,'N'),1086:(13442,'W'),1087:(13440,'E')}
INSIDE=[2200,5128,5185,8180,8188,8246,10993,11015,12956]+list(range(13414,13427))
OUT=[5222]+list(range(13427,13440))
# --- states
(M/'history/states/1084-aot_gates.txt').unlink()
for s,(p,n) in GATES.items():
    w(f'history/states/{s}-spike_gate_{n}.txt',f'''state = {{
	id = {s}
	name = "STATE_{s}"
	manpower = 75000
	state_category = town
	history = {{
		owner = HUM
		add_core_of = HUM
		victory_points = {{ {p} 5 }}
		buildings = {{
			infrastructure = 2
			{p} = {{ bunker = 5 }}
		}}
	}}
	provinces = {{ {p} }}
	local_supplies = 0.0
}}
''')
for f,o in (('543-Madagascar','HUM'),('1082-aot_wall_maria','HUM'),('1083-aot_outside','TTN')):
    q=M/f'history/states/{f}.txt'; q.write_text(q.read_text('utf-8').replace('owner = FRA',f'owner = {o}').replace('add_core_of = MAD',f'add_core_of = {o}'),'utf-8')
# --- buildings.txt: every gate state gets the full set of positions
C={1084:(3535,1880),1085:(3535,1668),1086:(3448,1774),1087:(3623,1774)}
b=M/'map/buildings.txt'; keep=[];g=[]
for l in b.read_text('utf-8').splitlines(): (g if l.startswith('1084;') else keep).append(l)
near={s:[] for s in C}
for l in g:
    f=l.split(';'); x,y=float(f[2]),2048-float(f[4])
    near[min(C,key=lambda s:(C[s][0]-x)**2+(C[s][1]-y)**2)].append(f)
want={'arms_factory':6,'industrial_complex':6,'anti_air_building':3}
types=sorted({l.split(';')[1] for l in g})
for s in C:
    for t in types:
        have=[f for f in near[s] if f[1]==t]
        i=0
        while len(have)<want.get(t,1):
            have.append([str(s),t]+near[s][i%len(near[s])][2:]); i+=1
        keep+=[';'.join([str(s)]+f[1:]) for f in have]
b.write_text('\n'.join(keep),'utf-8')
# --- countries
w('common/country_tags/spike_tags.txt','HUM = "countries/SpikeHumans.txt"\nTTN = "countries/SpikeTitans.txt"\n')
for n,c in (('Humans','60 90 160'),('Titans','150 40 40')):
    w(f'common/countries/Spike{n}.txt',f'graphical_culture = western_european_gfx\ngraphical_culture_2d = western_european_2d\ncolor = {{ {c} }}\n')
for t,n,cap in (('HUM','Humans',543),('TTN','Titans',1083)):
    w(f'history/countries/{t} - Spike{n}.txt',f'''capital = {cap}
set_technology = {{ infantry_weapons = 1 }}
set_politics = {{
	ruling_party = neutrality
	last_election = "1935.1.1"
	election_frequency = 48
	elections_allowed = no
}}
set_popularities = {{
	democratic = 0
	fascism = 0
	communism = 0
	neutrality = 100
}}
''')
    for d,z in (('',(82,52)),('medium/',(41,26)),('small/',(10,7))):
        q=M/f'gfx/flags/{d}{t}.tga'; q.parent.mkdir(parents=True,exist_ok=True); q.write_bytes(bytes([0,0,2]+[0]*9+[z[0],0,z[1],0,32,8])+bytes([160,90,60,255] if t=='HUM' else [40,40,150,255])*(z[0]*z[1]))
regs=lambda k:'\n'.join(f'\t\tinfantry = {{ x = {i//4} y = {i%4} }}' for i in range(k))
def oob(name,tmpl,units):
    w(f'history/units/{name}.txt',f'division_template = {{\n\tname = "{tmpl}"\n\tregiments = {{\n{regs(8)}\n\t}}\n\tsupport = {{ }}\n}}\nunits = {{\n'+''.join(f'\tdivision = {{\n\t\tname = "{tmpl} {i+1}"\n\t\tlocation = {p}\n\t\tdivision_template = "{tmpl}"\n\t\tstart_experience_factor = 0.3\n\t\tstart_equipment_factor = 1.0\n\t}}\n' for i,p in enumerate(units))+'}\n')
oob('HUM_spike','Wall Garrison',[p for p,_ in GATES.values() for _ in (0,1)])
oob('TTN_spike','Titan Horde',[13429]*4+[13435]*4+[13433]*2+[5222]*2)
q=M/'history/units/TTN_spike.txt'; t=q.read_text('utf-8'); q.write_bytes((t[:t.index('units = {')].replace('Titan Horde','Titan Wave').replace('\t\tinfantry = { x = 1 y = 3 }\n','')+t).encode())
oob('TTN_march','Titan Horde',[5222])
# --- loc
names={'HUM':'Spike Humans','TTN':'Spike Titans'}
L=''.join(f' {t}{i}:0 "{n}"\n {t}{i}_DEF:0 "{n}"\n {t}{i}_ADJ:0 "{n}"\n' for t,n in names.items() for i in ('','_neutrality','_democratic','_fascism','_communism'))
L+=''.join(f' STATE_{s}:0 "Gate {n}"\n' for s,(p,n) in GATES.items())+' spike_titan:0 "Titan Biology"\n spike_vs_ttn:0 "Targeted at Titans"\n spike_vs_other:0 "Targeted at Germany"\n spike_wave_boost:0 "Wave"\n'
for q in (M/'localisation').rglob('*.yml'):
    q.write_text(re.sub(r' STATE_1084:.*\n','',q.read_text('utf-8-sig')),'utf-8-sig')
w('localisation/english/spike_l_english.yml','l_english:\n'+L,True)
# --- ideas
w('common/ideas/spike.txt','''ideas = {
	country = {
		spike_titan = {
			picture = generic_attack_soviet_union
			modifier = {
				out_of_supply_factor = -1
				attrition = -1
				no_supply_grace = 720
				supply_consumption_factor = -0.99
			}
		}
		spike_vs_ttn = {
			picture = generic_attack_soviet_union
			targeted_modifier = {
				tag = TTN
				attack_bonus_against = 3
				defense_bonus_against = 3
			}
		}
		spike_vs_other = {
			picture = generic_attack_soviet_union
			targeted_modifier = {
				tag = GER
				attack_bonus_against = 3
				defense_bonus_against = 3
			}
		}
		spike_plain = {
			picture = generic_attack_soviet_union
			modifier = { army_attack_factor = 3 army_defence_factor = 3 }
		}
		spike_vs_ttn_small = {
			picture = generic_attack_soviet_union
			targeted_modifier = { tag = TTN attack_bonus_against = 0.4 defense_bonus_against = 0.4 }
		}
		spike_ttn_weak = {
			picture = generic_attack_soviet_union
			modifier = { army_attack_factor = -0.5 army_defence_factor = -0.5 }
		}
		spike_ttn_plain = {
			picture = generic_attack_soviet_union
			modifier = { army_attack_factor = 3 }
		}
		spike_ttn_vs_hum = {
			picture = generic_attack_soviet_union
			targeted_modifier = { tag = HUM attack_bonus_against = 3 }
		}
		spike_vs_ttn_army = {
			picture = generic_attack_soviet_union
			targeted_modifier = { tag = TTN army_attack_factor = 3 army_defence_factor = 3 }
		}
		spike_wave_boost = {
			picture = generic_attack_soviet_union
			modifier = {
				army_attack_factor = 1.5
			}
		}
	}
}
''')
# --- AI
def strat(name,tag,enable,items):
    return f'{name} = {{\n\tallowed = {{ tag = {tag} }}\n\tenable = {{ {enable} }}\n\tabort_when_not_enabled = yes\n'+''.join('\tai_strategy = {\n'+''.join(f'\t\t{x}\n' for x in i)+'\t}\n' for i in items)+'}\n'
hold=lambda o:['type = front_control','country_trigger = { always = yes }','ratio = 0.0','priority = 10',f'ordertype = {o}','execute_order = no','manual_attack = no']
rush=lambda tgt:['type = front_control',tgt,'ratio = 0.0','priority = 100','ordertype = front','execution_type = rush','execute_order = yes','manual_attack = yes']
req=lambda s,v:['type = front_unit_request',f'state = {s}',f'value = {v}']
w('common/ai_strategy/spike.txt',
 strat('spike_hum_hold','HUM','always = yes',[hold('front'),hold('invasion')])+
 strat('spike_ttn_hold','TTN','spike_passive = yes',[hold('front'),hold('invasion')])+
 strat('spike_ttn_wave_w','TTN','has_global_flag = spike_wave_w',[rush('state = 1086'),req(1086,300)])+
 strat('spike_ttn_wave_e','TTN','has_global_flag = spike_wave_e',[rush('state = 1087'),req(1087,300)])+
 strat('spike_ttn_pre_w','TTN','has_global_flag = spike_pre_w',[req(1086,1000)])+
 strat('spike_ttn_pre_e','TTN','has_global_flag = spike_pre_e',[req(1087,1000)])+
 strat('spike_ttn_rush','TTN','spike_rush = yes',[rush('country_trigger = { always = yes }'),['type = garrison','value = -1000'],['type = front_unit_request','tag = HUM','value = 500']]))
# --- scenarios
T=lambda v:'yes' if v else 'no'
SC={'S1_no_strategy':dict(),'S2_waves':dict(passive=1,timeline=1),'S3_march':dict(rush=1,march=1),'S4a_mod_vs_ttn':dict(rush=1,vs_ttn=1),'S4b_mod_vs_other':dict(rush=1,vs_other=1),'S5_waves2':dict(passive=1,timeline2=1),'M0_none':dict(rush=1,short=1),'M1_hum_plain':dict(rush=1,short=1,hum_plain=1),'M2_hum_vs_ttn_3':dict(rush=1,short=1,vs_ttn=1),'M3_hum_vs_ttn_04':dict(rush=1,short=1,vs_ttn_small=1),'M4_ttn_weak':dict(rush=1,short=1,ttn_weak=1),'M5_ttn_plain':dict(rush=1,short=1,ttn_plain=1),'M6_ttn_vs_hum_3':dict(rush=1,short=1,ttn_vs_hum=1),'M7_hum_vs_ttn_army':dict(rush=1,short=1,vs_ttn_army=1),'M8_hum_vs_ttn_early':dict(rush=1,short=1,vs_ttn_early=1),'M9_hum_vs_ttn_army_early':dict(rush=1,short=1,vs_ttn_army_early=1),'S6_waves3':dict(passive=1,timeline3=1),'S7_delete':dict(passive=1,timeline3=1,end110=1)}
def sc(n): return ''.join(f'spike_{k} = {{ always = {T(SC[n].get(k))} }}\n' for k in ('passive','timeline','timeline2','timeline3','end110','rush','march','short','vs_ttn','vs_other','vs_ttn_small','hum_plain','ttn_weak','ttn_plain','ttn_vs_hum','vs_ttn_army','vs_ttn_early','vs_ttn_army_early'))
for n in SC:
    q=O/'scenarios'/n/'spike_scenario.txt'; q.parent.mkdir(parents=True); q.write_text(sc(n))
w('common/scripted_triggers/spike_scenario.txt',sc('S2_waves'))
# --- probes
def cnt(tag,st,var): # tag scope
    return f'\t{tag} = {{\n\t\tset_variable = {{ global.{var} = 0 }}\n'+''.join(f'\t\tif = {{ limit = {{ divisions_in_state = {{ state = {st} size > {i} }} }} add_to_variable = {{ global.{var} = 1 }} }}\n' for i in range(30))+'\t}\n'
def cas(tag):
    return f'\t{tag} = {{\n\t\tset_variable = {{ global.c_{tag} = 0 }}\n'+''.join(f'\t\tif = {{ limit = {{ casualties > {v} }} set_variable = {{ global.c_{tag} = {v} }} }}\n' for v in list(range(0,20000,250))+list(range(20000,80001,2000)))+'\t}\n'
e='spike_probe = {\n'
line='spike|day|[?global.spk_day]|[GetDateText]'
e+=cas('HUM')+cas('TTN')
for s in GATES: e+=cnt('HUM',s,f'h{s}')+cnt('TTN',s,f't{s}')
for s in (543,1083,1082): e+=cnt('HUM',s,f'h{s}')+cnt('TTN',s,f't{s}')
for s in GATES:
    e+=f'\tset_variable = {{ global.o{s} = 0 }}\n\t{s} = {{\n'
    for v in (95,80,60,40,20): e+=f'\t\tif = {{ limit = {{ any_state_division = {{ unit_organization < 0.{v:02d} }} }} set_variable = {{ global.o{s} = {100-v} }} }}\n'
    e+='\t}\n'
e+='\tset_variable = { global.strout = 0 }\n\t1083 = {\n'+''.join(f'\t\tif = {{ limit = {{ any_state_division = {{ unit_strength < 0.{v} }} }} set_variable = {{ global.strout = {100-v} }} }}\n' for v in (95,80,60,40,20))+'\t}\n'
e+='\tset_variable = { global.titorg = 0 }\n\t1083 = {\n'+''.join(f'\t\tif = {{ limit = {{ any_state_division = {{ unit_organization < 0.{v} }} }} set_variable = {{ global.titorg = {100-v} }} }}\n' for v in (95,80,60,40,20))+'\t}\n'
e+='\tlog = "'+line+'|cas H[?global.c_HUM] T[?global.c_TTN]|'+'|'.join(f'{n} h[?global.h{s}] t[?global.t{s}] orgloss[?global.o{s}]' for s,(p,n) in GATES.items())+'|in h[?global.h543] t[?global.t543]|out h[?global.h1083] t[?global.t1083] strloss[?global.strout] orgloss[?global.titorg]|wall h[?global.h1082] t[?global.t1082]"\n'
for t,o,ps in (('TTN','HUM',INSIDE+[p for p,_ in GATES.values()]),('HUM','TTN',OUT)):
  for p in ps:
    e+=f'\tif = {{ limit = {{ {t} = {{ controls_province = {p} }} NOT = {{ has_global_flag = spk_{p} }} }} set_global_flag = spk_{p} log = "spike|take|[?global.spk_day]|{t}|{p}" }}\n'
    e+=f'\tif = {{ limit = {{ {o} = {{ controls_province = {p} }} has_global_flag = spk_{p} }} clr_global_flag = spk_{p} log = "spike|take|[?global.spk_day]|{o}|{p}" }}\n'
WALL=[13444,13445,13446,13447]
for p in WALL:
    e+=f'\tif = {{ limit = {{ TTN = {{ controls_province = {p} }} NOT = {{ has_global_flag = spk_{p} }} }} set_global_flag = spk_{p} log = "spike|wallcontrol|[?global.spk_day]|TTN|{p}" }}\n'
e+='}\n'
fort='spike_log_forts = {\n'+''.join(f'\t{s} = {{\n\t\tif = {{ limit = {{ any_province_building_level = {{ province = {{ id = {p} }} building = bunker level > 0 }} }} log = "spike|fort|{n}|yes" }}\n\t\telse = {{ log = "spike|fort|{n}|no" }}\n\t}}\n' for s,(p,n) in GATES.items())+'}\n'
at=lambda d,x:f'\tif = {{ limit = {{ check_variable = {{ global.spk_day = {d} }} }} {x} }}\n'
tl='spike_timeline = {\n'+at(45,'set_global_flag = spike_wave_w TTN = { add_ideas = spike_wave_boost } log = "spike|phase|wave_w_on"')+at(75,'clr_global_flag = spike_wave_w TTN = { remove_ideas = spike_wave_boost } log = "spike|phase|wave_w_off"')+at(120,'set_global_flag = spike_wave_e TTN = { add_ideas = spike_wave_boost } log = "spike|phase|wave_e_on"')+at(150,'clr_global_flag = spike_wave_e TTN = { remove_ideas = spike_wave_boost } log = "spike|phase|wave_e_off"')+at(180,'TTN = { country_event = { id = spike.1 } }')+at(181,'TTN = { spike_log_forts = yes }')+'}\n'
tl2='spike_run_timeline2 = {\n'+at(31,'set_global_flag = spike_pre_w log = "spike|phase|pre_w"')+at(45,'set_global_flag = spike_wave_w TTN = { add_ideas = spike_wave_boost } log = "spike|phase|wave_w_on"')+at(75,'clr_global_flag = spike_pre_w clr_global_flag = spike_wave_w TTN = { remove_ideas = spike_wave_boost } 1083 = { teleport_armies = { to_province = 5222 limit = { tag = TTN } } } log = "spike|phase|wave_w_off_teleport"')+at(106,'set_global_flag = spike_pre_e log = "spike|phase|pre_e"')+at(120,'set_global_flag = spike_wave_e TTN = { add_ideas = spike_wave_boost } log = "spike|phase|wave_e_on"')+at(150,'clr_global_flag = spike_pre_e clr_global_flag = spike_wave_e TTN = { remove_ideas = spike_wave_boost } damage_units = { state = 1083 limit = { tag = TTN } org_damage = 0.95 str_damage = 0 ratio = yes army = yes } log = "spike|phase|wave_e_off_orgdamage"')+at(180,'1084 = { set_building_level = { type = bunker level = 0 province = { id = 13443 } } } log = "spike|phase|fort_s_removed_only"')+at(181,'TTN = { spike_log_forts = yes }')+'}\n'
spawn=lambda p:'1083 = { create_unit = { division = "name = \\"Wave\\" division_template = \\"Titan Wave\\" start_experience_factor = 0.3 start_equipment_factor = 1.0" prioritize_location = '+str(p)+' count = 4 owner = TTN } }'
gone='TTN = { remove_ideas = spike_wave_boost delete_units = { division_template = "Titan Wave" disband = no } }'
orgd=' damage_units = { state = 1083 limit = { tag = TTN } org_damage = 0.95 str_damage = 0 ratio = yes army = yes }'
tl3='spike_run_timeline3 = {\n'+at(31,'set_global_flag = spike_pre_w '+spawn(13429)+' log = "spike|phase|pre_w_spawn"')+at(45,'set_global_flag = spike_wave_w TTN = { add_ideas = spike_wave_boost } log = "spike|phase|wave_w_on"')+at(75,'clr_global_flag = spike_pre_w clr_global_flag = spike_wave_w '+gone+' log = "spike|phase|wave_w_off_delete"')+at(136,'set_global_flag = spike_pre_e '+spawn(13435)+' log = "spike|phase|pre_e_spawn"')+at(150,'set_global_flag = spike_wave_e TTN = { add_ideas = spike_wave_boost } log = "spike|phase|wave_e_on"')+at(180,'clr_global_flag = spike_pre_e clr_global_flag = spike_wave_e '+gone+orgd+' log = "spike|phase|wave_e_off_delete_org"')+'}\n'
w('common/scripted_effects/spike.txt',e+fort+tl+tl2+tl3)
w('events/spike.txt','''add_namespace = spike

country_event = {
	id = spike.1
	hidden = yes
	is_triggered_only = yes
	immediate = {
		log = "spike|phase|breach"
		spike_log_forts = yes
		1084 = {
			set_building_level = {
				type = bunker
				level = 0
				province = { id = 13443 }
			}
		}
		543 = {
			create_unit = {
				division = "name = \\"Breach Titans\\" division_template = \\"Titan Horde\\" start_experience_factor = 0.3 start_equipment_factor = 1.0"
				prioritize_location = 13421
				allow_spawning_on_enemy_provs = yes
				count = 2
				owner = TTN
			}
		}
	}
}
''')
w('common/on_actions/spike.txt','''on_actions = {
	on_startup = {
		effect = {
			log = "spike|startup"
			set_variable = { global.spk_day = 0 }
			HUM = {
				if = { limit = { spike_vs_ttn_early = yes } add_ideas = spike_vs_ttn }
				if = { limit = { spike_vs_ttn_army_early = yes } add_ideas = spike_vs_ttn_army }
			}
			TTN = {
				add_manpower = 300000
				add_equipment_to_stockpile = { type = infantry_equipment_0 amount = 5000 producer = TTN }
				add_ideas = spike_titan
				if = {
					limit = { spike_march = yes }
					load_oob = "TTN_march"
				}
				else = { load_oob = "TTN_spike" }
				if = { limit = { spike_ttn_weak = yes } add_ideas = spike_ttn_weak }
				if = { limit = { spike_ttn_plain = yes } add_ideas = spike_ttn_plain }
				if = { limit = { spike_ttn_vs_hum = yes } add_ideas = spike_ttn_vs_hum }
				declare_war_on = { target = HUM type = annex_everything }
			}
			HUM = {
				if = {
					limit = { spike_march = no }
					add_equipment_to_stockpile = { type = infantry_equipment_0 amount = 5000 producer = HUM }
					load_oob = "HUM_spike"
				}
				if = { limit = { spike_vs_ttn = yes } add_ideas = spike_vs_ttn }
				if = { limit = { spike_vs_other = yes } add_ideas = spike_vs_other }
				if = { limit = { spike_vs_ttn_small = yes } add_ideas = spike_vs_ttn_small }
				if = { limit = { spike_vs_ttn_army = yes } add_ideas = spike_vs_ttn_army }
				if = { limit = { spike_hum_plain = yes } add_ideas = spike_plain }
			}
			TTN = { spike_log_forts = yes }
		}
	}
	on_daily_TTN = {
		effect = {
			add_to_variable = { global.spk_day = 1 }
			if = { limit = { spike_timeline = yes } spike_run_timeline = yes }
			if = { limit = { spike_timeline2 = yes } spike_run_timeline2 = yes }
			if = { limit = { spike_timeline3 = yes } spike_run_timeline3 = yes }
			spike_probe = yes
			if = { limit = { spike_short = yes check_variable = { global.spk_day > 59 } } log = "spike|end" }
			if = { limit = { spike_end110 = yes check_variable = { global.spk_day > 109 } } log = "spike|end" }
			if = { limit = { check_variable = { global.spk_day > 239 } } log = "spike|end" }
		}
	}
}
''')
q=M/'common/scripted_effects/spike.txt'; q.write_text(q.read_text('utf-8').replace('spike_timeline = {','spike_run_timeline = {'))
(M/'descriptor.mod').write_text('version="0.0.1"\nname="AoT Spike 05"\ntags={\n\t"Map"\n}\nsupported_version="1.20.*"\n')
