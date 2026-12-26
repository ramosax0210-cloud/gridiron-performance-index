/* Run-defence inputs, pulled 2026-11-30 20:03 UTC
   RD[team] = { key:[thisSeason, lastSeason] }  (lastSeason null where not published)
     ypc   opponent yards per rush attempt      ruyds opponent rushing yards per game
     rutd  opponent rushing TDs per game        ru1d  opponent rushing first-down %
     pts   opponent points per game             cmp   opponent completion % (passing)
     dsucc defensive success % allowed          dexpl defensive explosive % allowed */
const RD_STAMP = "2026-11-30 20:03 UTC";
const RD_SOURCES = ["teamrankings.com/nfl/stat/opponent-yards-per-rush-attempt","teamrankings.com/nfl/stat/opponent-rushing-yards-per-game","teamrankings.com/nfl/stat/opponent-rushing-touchdowns-per-game","teamrankings.com/nfl/stat/opponent-rushing-first-down-pct","teamrankings.com/nfl/stat/opponent-points-per-game","teamrankings.com/nfl/stat/opponent-completion-pct","muffed.ai/stats/team-success-explosive"];
const RD = {"ARI":{ypc:[4.1,4.4],ruyds:[124.8,126.9],rutd:[1.2,1.1],ru1d:[37.85,35.26],pts:[29.2,28.7],cmp:[65.54,65.56],dsucc:[45.4,null],dexpl:[5.2,null],osucc:[43.4,null],oexpl:[4,null]},
"ATL":{ypc:[4.4,4.6],ruyds:[118,126.2],rutd:[1.1,0.7],ru1d:[33.33,36.92],pts:[26,23.6],cmp:[65.71,62.57],dsucc:[46,null],dexpl:[6,null],osucc:[43.2,null],oexpl:[6.6,null]},
"BAL":{ypc:[3.7,4.2],ruyds:[106.8,106.6],rutd:[1.3,1.1],ru1d:[32.49,32.63],pts:[26.7,23.4],cmp:[65.52,63.84],dsucc:[45.1,null],dexpl:[5.9,null],osucc:[45.1,null],oexpl:[5.7,null]},
"BUF":{ypc:[4,5.1],ruyds:[92.3,133.6],rutd:[0.7,1.3],ru1d:[27.44,42.11],pts:[19.8,22.2],cmp:[58.31,59.44],dsucc:[44.2,null],dexpl:[5.6,null],osucc:[48.1,null],oexpl:[7,null]},
"CAR":{ypc:[4.6,4.4],ruyds:[127.3,122.9],rutd:[1.6,1.2],ru1d:[33.02,36.02],pts:[26.9,23],cmp:[64.29,65.57],dsucc:[43.1,null],dexpl:[4.4,null],osucc:[43.3,null],oexpl:[6.2,null]},
"CHI":{ypc:[5,4.9],ruyds:[107.8,131.4],rutd:[1,0.9],ru1d:[27.27,35.13],pts:[21.1,24.3],cmp:[62.24,64.25],dsucc:[42.2,null],dexpl:[7,null],osucc:[46.9,null],oexpl:[6.4,null]},
"CIN":{ypc:[4.9,5.2],ruyds:[122.9,147.1],rutd:[0.8,1.1],ru1d:[32.02,36.83],pts:[20.4,28.9],cmp:[61.48,65.17],dsucc:[44.9,null],dexpl:[7.4,null],osucc:[49.8,null],oexpl:[5.6,null]},
"CLE":{ypc:[4.4,4.2],ruyds:[121.5,116.4],rutd:[0.7,0.8],ru1d:[38.65,35.79],pts:[21.5,22.3],cmp:[59.43,63.24],dsucc:[41.6,null],dexpl:[5.9,null],osucc:[42.3,null],oexpl:[6.1,null]},
"DAL":{ypc:[5.1,4.7],ruyds:[144.6,125.5],rutd:[1.3,1.4],ru1d:[33.08,36.46],pts:[29.3,30.1],cmp:[67.01,68.53],dsucc:[48.2,null],dexpl:[7.8,null],osucc:[49.3,null],oexpl:[5.9,null]},
"DEN":{ypc:[4.6,3.9],ruyds:[125.4,98.5],rutd:[0.5,0.6],ru1d:[34.82,31.86],pts:[21.5,18.5],cmp:[59.09,57.89],dsucc:[40.9,null],dexpl:[5.8,null],osucc:[39.3,null],oexpl:[4.1,null]},
"DET":{ypc:[4.2,4.4],ruyds:[98.2,114.5],rutd:[0.9,0.9],ru1d:[28.99,30],pts:[23.5,24.3],cmp:[64.11,61.62],dsucc:[46.3,null],dexpl:[6.9,null],osucc:[50.8,null],oexpl:[6.2,null]},
"GB":{ypc:[4.2,4.2],ruyds:[122.8,116.3],rutd:[1.3,0.9],ru1d:[35.81,35.31],pts:[22.5,21.7],cmp:[63.32,64.32],dsucc:[45.3,null],dexpl:[4.7,null],osucc:[41.2,null],oexpl:[7.7,null]},
"HOU":{ypc:[3.8,3.9],ruyds:[99,92.7],rutd:[1.2,0.7],ru1d:[33.33,29.8],pts:[22.3,17.3],cmp:[61.29,58.93],dsucc:[40.8,null],dexpl:[6.9,null],osucc:[42.7,null],oexpl:[6.4,null]},
"IND":{ypc:[4.7,3.9],ruyds:[134.5,101.9],rutd:[1,0.9],ru1d:[36.82,33.06],pts:[27.6,24.2],cmp:[61.85,63.32],dsucc:[43.3,null],dexpl:[7.3,null],osucc:[41.2,null],oexpl:[5,null]},
"JAX":{ypc:[3.8,3.9],ruyds:[92.6,85.2],rutd:[0.6,0.8],ru1d:[30.3,27.19],pts:[17,20.2],cmp:[65.33,63.28],dsucc:[41.7,null],dexpl:[4.7,null],osucc:[47.8,null],oexpl:[7.3,null]},
"KC":{ypc:[3.7,4],ruyds:[101.9,105.7],rutd:[0.6,0.8],ru1d:[35.96,35.4],pts:[16,19.3],cmp:[59.57,66.8],dsucc:[40.8,null],dexpl:[4.2,null],osucc:[49.2,null],oexpl:[6.3,null]},
"LAC":{ypc:[4,4.4],ruyds:[119,107.6],rutd:[1.5,0.9],ru1d:[34.67,36.51],pts:[27.4,19.8],cmp:[67.69,60.56],dsucc:[46.1,null],dexpl:[5.5,null],osucc:[38.8,null],oexpl:[4.7,null]},
"LAR":{ypc:[3.9,4.2],ruyds:[93,110.1],rutd:[0.4,0.6],ru1d:[29.21,32.31],pts:[18.2,21.3],cmp:[60.88,63.08],dsucc:[39.9,null],dexpl:[4.8,null],osucc:[49.9,null],oexpl:[5,null]},
"LV":{ypc:[4.8,3.9],ruyds:[143.4,116.8],rutd:[1.3,1.3],ru1d:[35.19,38.18],pts:[28.3,25.4],cmp:[65.04,68.51],dsucc:[50.3,null],dexpl:[6.6,null],osucc:[42,null],oexpl:[5.9,null]},
"MIA":{ypc:[3.8,4.8],ruyds:[112.4,132.4],rutd:[0.8,1.1],ru1d:[37.38,34.69],pts:[24.8,24.9],cmp:[71.06,72.04],dsucc:[47.9,null],dexpl:[6,null],osucc:[36.9,null],oexpl:[4.9,null]},
"MIN":{ypc:[4.3,4],ruyds:[117.6,124.1],rutd:[0.7,0.8],ru1d:[40,47.68],pts:[15.9,19.6],cmp:[60.77,62.42],dsucc:[39.9,null],dexpl:[4.5,null],osucc:[41.2,null],oexpl:[4.9,null]},
"NE":{ypc:[4.1,4.1],ruyds:[109.3,99.2],rutd:[1,0.5],ru1d:[32.86,34.7],pts:[22.9,17.9],cmp:[65.06,63.06],dsucc:[44.2,null],dexpl:[6.4,null],osucc:[46.3,null],oexpl:[7,null]},
"NO":{ypc:[4.3,4],ruyds:[130.9,120.6],rutd:[1.3,0.7],ru1d:[38.74,38.98],pts:[25.1,22.5],cmp:[64.26,63.54],dsucc:[45.2,null],dexpl:[6.2,null],osucc:[41.5,null],oexpl:[4.4,null]},
"NYG":{ypc:[4.6,5.3],ruyds:[123.5,145.3],rutd:[0.9,1.2],ru1d:[33.5,36.29],pts:[22.2,25.8],cmp:[60.89,65.09],dsucc:[42.7,null],dexpl:[6,null],osucc:[42.2,null],oexpl:[6.3,null]},
"NYJ":{ypc:[4.4,4.4],ruyds:[132.3,139.5],rutd:[1.2,1.2],ru1d:[37.75,35.75],pts:[24.2,29.6],cmp:[64.49,65.24],dsucc:[47.4,null],dexpl:[4.9,null],osucc:[46.5,null],oexpl:[5.7,null]},
"PHI":{ypc:[4.1,4.2],ruyds:[123.5,121.7],rutd:[1.2,1.1],ru1d:[34.38,39.66],pts:[25,19.3],cmp:[61.56,56.94],dsucc:[43.5,null],dexpl:[5.8,null],osucc:[36.3,null],oexpl:[4.6,null]},
"PIT":{ypc:[3.6,4.3],ruyds:[83,115.9],rutd:[0.5,0.6],ru1d:[30.2,34.85],pts:[18.7,23.2],cmp:[65.19,64.65],dsucc:[41.6,null],dexpl:[6.3,null],osucc:[40.7,null],oexpl:[6,null]},
"SEA":{ypc:[3.4,3.8],ruyds:[88,93.2],rutd:[0.7,0.5],ru1d:[36.9,27.71],pts:[17.7,16.9],cmp:[62.46,62.2],dsucc:[38.5,null],dexpl:[3.6,null],osucc:[43.3,null],oexpl:[5.5,null]},
"SF":{ypc:[3.5,4.4],ruyds:[83.9,113.1],rutd:[0.5,0.9],ru1d:[25.87,35.6],pts:[20.3,22.7],cmp:[66.17,67.61],dsucc:[43.6,null],dexpl:[4.5,null],osucc:[52.3,null],oexpl:[7.2,null]},
"TB":{ypc:[3.6,4.3],ruyds:[82.1,99.1],rutd:[0.5,0.9],ru1d:[34.13,27.3],pts:[20.9,24.2],cmp:[62.69,66.73],dsucc:[43.3,null],dexpl:[5.1,null],osucc:[41.6,null],oexpl:[4.7,null]},
"TEN":{ypc:[4.1,4.3],ruyds:[123.9,114.6],rutd:[1.6,1.2],ru1d:[33.07,31.66],pts:[29.7,28.1],cmp:[73.05,68.87],dsucc:[49.7,null],dexpl:[6.9,null],osucc:[45.2,null],oexpl:[4.7,null]},
"WSH":{ypc:[3.9,4.8],ruyds:[101.5,141.8],rutd:[0.8,1.1],ru1d:[32.42,34.57],pts:[23.6,26.5],cmp:[65.16,64.81],dsucc:[47.3,null],dexpl:[5.3,null],osucc:[42.8,null],oexpl:[6.2,null]}};
