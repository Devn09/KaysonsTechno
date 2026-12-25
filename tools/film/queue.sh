P=/home/claude/bl/bin/python; F=/home/claude/v13/fr; mkdir -p $F $F/still; cd /home/claude/v13/scenes
r(){ $P run.py "$@" 2>&1 | grep "^frame\|^still\|Error:"; }
r dive $F/dive 1280 720 40 .05 N40
r glandopen $F/gland 1280 720 44 .045 N40
r opening $F/open 1280 720 40 .05 N40
r cast $F/cast 960 640 40 .05 N20 loop
r coat $F/coat 960 640 36 .05 N20
r machine $F/machine 960 640 36 .05 N20 loop
r design $F/design 960 640 36 .05 N16 loop
r test $F/test 960 640 40 .05 N11
S=$F/still
r right $S/right.png 1760 990 80 .03 0
r xray $S/xray.png 1600 900 80 .03 0
r plug $S/plug.png 1760 990 80 .03 0.8
r opening $S/opened.png 1760 990 80 .03 1
r dive $F/dive_p 600 1200 36 .05 N24
r glandopen $F/gland_p 600 1200 40 .05 N24
r opening $F/open_p 600 1200 36 .05 N24
r head $S/head_p.png 900 1500 64 .04 0
r plug $S/plug_p.png 900 1500 64 .04 0.8
echo QUEUE_DONE
