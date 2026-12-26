/* Passing-defence inputs, pulled 2026-11-30 20:03 UTC
   PD[team] = { key:[thisSeason, lastSeason] }
     sackg sacks per game (by this defence)   sackp sack %
     payds opponent passing yards per game    ypa   opponent yards per pass attempt
     patd  opponent passing TDs per game       blitz blitz rate     intg interceptions per game
   PDQB[name] = [team, att, sacks, knockdowns, hurries, blitzes, poorThrows, rating, airYdsAvg] */
const PD_STAMP = "2026-11-30 20:03 UTC";
const PD_SOURCES = ["teamrankings.com/nfl/stat/sacks-per-game","teamrankings.com/nfl/stat/sack-pct","teamrankings.com/nfl/stat/opponent-passing-yards-per-game","teamrankings.com/nfl/stat/opponent-yards-per-pass-attempt","teamrankings.com/nfl/stat/opponent-passing-touchdowns-per-game","muffed.ai/stats/defense-blitz-rate","statmuse.com/nfl/ask/most-interceptions-nfl-defense-2026"];
const PD = {"ARI":{sackg:[1.9,1.8],sackp:[6.1,4.98],payds:[220.3,230.8],ypa:[7.5,6.9],patd:[2.1,1.8],blitz:[33.5,null],intg:[0.417,null]},
"ATL":{sackg:[2,3.4],sackp:[5.45,9.73],payds:[234.1,200.4],ypa:[6.7,6.4],patd:[1.8,1.6],blitz:[25.4,null],intg:[0,null]},
"BAL":{sackg:[2.5,1.8],sackp:[7.37,4.58],payds:[228,247.9],ypa:[7.3,6.7],patd:[1.3,1.4],blitz:[33.2,null],intg:[0,null]},
"BUF":{sackg:[2.2,1.9],sackp:[5.62,6.41],payds:[220.9,165.9],ypa:[6,5.8],patd:[1.4,1.3],blitz:[35.7,null],intg:[0.727,null]},
"CAR":{sackg:[1.7,1.7],sackp:[4.63,5.34],payds:[212.9,209],ypa:[6.1,6.9],patd:[1.4,1.3],blitz:[30.9,null],intg:[0.7,null]},
"CHI":{sackg:[3,2.1],sackp:[8.87,6.05],payds:[224.4,232.3],ypa:[7.3,7.1],patd:[1.4,1.9],blitz:[35,null],intg:[0.818,null]},
"CIN":{sackg:[2.8,2.1],sackp:[7.56,6.15],payds:[222.7,233.8],ypa:[6.5,7.4],patd:[1.1,1.9],blitz:[17,null],intg:[0.545,null]},
"CLE":{sackg:[3,3.1],sackp:[8.62,9.81],payds:[196.5,167.2],ypa:[6.2,5.8],patd:[1.5,1.5],blitz:[27.3,null],intg:[0.636,null]},
"DAL":{sackg:[2.7,2.1],sackp:[7.67,5.92],payds:[243.2,251.5],ypa:[7.6,7.7],patd:[2,2.1],blitz:[21.9,null],intg:[0,null]},
"DEN":{sackg:[2.9,4],sackp:[7.48,10.43],payds:[221.2,184.9],ypa:[6.1,5.4],patd:[1.6,1.1],blitz:[35.3,null],intg:[0.818,null]},
"DET":{sackg:[3.6,2.9],sackp:[8.73,8.11],payds:[240.3,217.4],ypa:[6.3,6.7],patd:[2.1,1.8],blitz:[27.6,null],intg:[0.636,null]},
"GB":{sackg:[2.7,2.1],sackp:[7.33,5.84],payds:[203.6,202.9],ypa:[5.9,6.1],patd:[1.4,1.4],blitz:[35.6,null],intg:[1.364,null]},
"HOU":{sackg:[3.2,2.9],sackp:[8.6,8.55],payds:[231.4,177.6],ypa:[6.8,5.6],patd:[1.2,1.2],blitz:[23.6,null],intg:[0.545,null]},
"IND":{sackg:[2.3,2.3],sackp:[7.24,5.86],payds:[222.5,247.9],ypa:[7.7,6.7],patd:[1.8,1.4],blitz:[20.8,null],intg:[0,null]},
"JAX":{sackg:[1.9,1.8],sackp:[5.3,4.69],payds:[223.3,220.4],ypa:[6.5,5.9],patd:[1.1,1.4],blitz:[31.6,null],intg:[1.091,null]},
"KC":{sackg:[2,2.1],sackp:[5.6,6.43],payds:[195.2,195.8],ypa:[5.8,6.5],patd:[0.7,1.1],blitz:[27.4,null],intg:[0.818,null]},
"LAC":{sackg:[1.6,2.8],sackp:[5.25,8.55],payds:[222.8,182.9],ypa:[7.5,6.2],patd:[1.6,0.9],blitz:[23.8,null],intg:[0.818,null]},
"LAR":{sackg:[2,2.6],sackp:[6.08,6.85],payds:[187.8,225.6],ypa:[6.1,6.4],patd:[1.1,1.6],blitz:[27.8,null],intg:[1,null]},
"LV":{sackg:[2.2,2.2],sackp:[6.58,6.6],payds:[233.8,201],ypa:[7.6,6.5],patd:[2,1.4],blitz:[28.6,null],intg:[0.667,null]},
"MIA":{sackg:[1.6,2.3],sackp:[5.47,7.04],payds:[214.5,216.4],ypa:[7.6,7.1],patd:[1.7,1.7],blitz:[21.2,null],intg:[0.818,null]},
"MIN":{sackg:[3.7,2.9],sackp:[11.65,9.88],payds:[169.2,158.5],ypa:[6,6],patd:[0.8,0.9],blitz:[72.3,null],intg:[1.182,null]},
"NE":{sackg:[2.6,2.3],sackp:[7.61,6.65],payds:[232.8,185.7],ypa:[7.3,5.8],patd:[1.5,1.3],blitz:[35.2,null],intg:[0.727,null]},
"NO":{sackg:[2.7,2.6],sackp:[8.26,8.4],payds:[216.3,179.2],ypa:[7.1,6.2],patd:[1.5,1.5],blitz:[37.5,null],intg:[0,null]},
"NYG":{sackg:[1.8,2.3],sackp:[5.29,6.62],payds:[193.8,214.2],ypa:[6,6.6],patd:[1.6,1.5],blitz:[38.7,null],intg:[1,null]},
"NYJ":{sackg:[2.8,1.5],sackp:[8.81,4.81],payds:[188,216.1],ypa:[6.4,7.1],patd:[1.7,2.1],blitz:[36.6,null],intg:[0,null]},
"PHI":{sackg:[2.2,2.4],sackp:[6.06,6.95],payds:[226.6,195.1],ypa:[6.7,6.1],patd:[1.5,0.9],blitz:[23.9,null],intg:[0,null]},
"PIT":{sackg:[3,2.8],sackp:[7.89,7.33],payds:[221.4,243.9],ypa:[6.3,6.8],patd:[1,1.7],blitz:[29.1,null],intg:[0.818,null]},
"SEA":{sackg:[2.5,2.8],sackp:[7.59,7.32],payds:[155.5,202.1],ypa:[5,5.7],patd:[1,1.3],blitz:[24.1,null],intg:[0.818,null]},
"SF":{sackg:[2.4,1.2],sackp:[6.07,3.49],payds:[221,222.3],ypa:[6,6.6],patd:[1.6,1.6],blitz:[28.9,null],intg:[0.909,null]},
"TB":{sackg:[1.8,2.2],sackp:[5.1,6.12],payds:[220.1,238.2],ypa:[6.6,7.1],patd:[1.4,1.8],blitz:[43.1,null],intg:[1.6,null]},
"TEN":{sackg:[2,2.5],sackp:[5.6,7.55],payds:[270.8,230.5],ypa:[8,7.6],patd:[1.6,1.8],blitz:[25.7,null],intg:[0.818,null]},
"WSH":{sackg:[2,2.5],sackp:[5.23,7.22],payds:[240.7,242.5],ypa:[6.6,7.6],patd:[1.9,1.9],blitz:[42.5,null],intg:[0.909,null]}};
const PDQB = {"C.J. Stroud":["HOU",389,26,26,25,87,51,105,5.1],
"Dak Prescott":["DAL",448,18,44,47,112,69,104,5],
"Brock Purdy":["SF",290,14,24,23,85,39,118,5.2],
"Jordan Love":["GB",397,26,40,26,132,57,96,4.9],
"Kirk Cousins":["MIN",413,16,46,29,104,56,95,4.5],
"Patrick Mahomes II":["KC",366,14,47,21,94,51,103,3.6],
"Josh Allen":["BUF",323,23,27,18,102,44,87,4.4],
"Joe Burrow":["CIN",399,21,47,26,117,41,116,5.1]};
