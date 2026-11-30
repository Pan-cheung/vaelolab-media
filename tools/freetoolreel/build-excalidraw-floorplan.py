# Free tool Reel: Excalidraw cafe floor plan (Nov 30 2026). Run from a build dir with outro.mp4 and reel.ass.
import subprocess, sys
M='/tmp/claude-0/w/vaelolab-media/social/2026-11/'
R1=M+'raw/raw-excalidraw.mp4'; R2=M+'raw/raw-excalidraw-pricing.mp4'; VO=M+'vo-excalidraw-floorplan.mp3'
FONTS='/tmp/claude-0/w/fonts'
DLG='crop=1058:1880:11:0,scale=886:1574,pad=1080:1920:97:346:white'  # export dialog: drops the half visible third button, leaves a white band on top for the caption
PRC='crop=917:1630:76:290,scale=1080:1920,format=yuv420p,drawbox=x=0:y=0:w=1080:h=46:color=0xFBFAFF:t=fill'     # pricing cards below the sticky header (no half hidden plan pills at the top), bottom edge between two list rows
RECT='x=540:y=1760:w=126:h=128'; TXT='x=786:y=1760:w=126:h=128'; ARR='x=663:y=1760:w=126:h=128'
MENU='x=24:y=24:w=120:h=120'; EXP='x=48:y=366:w=672:h=120'; PNG='x=309:y=1793:w=230:h=120'
FREE='x=372:y=184:w=349:h=86'; ONE='x=18:y=549:w=433:h=86'; WARN='x=40:y=640:w=1000:h=140'
PRICE='x=278:y=225:w=538:h=86'; CLOUD='x=77:y=685:w=574:h=86'
segs=[(0.00,3.90,0,17.2,1.0,'scale=907:1613,pad=1080:1920:86:307:white',[]),  # hook: footage scaled so the hook sits above the plan inside the 3:4 grid crop
(3.90,7.56,0,0.0,1.95/3.66,'',[]),
(7.56,9.97,0,1.95,2.0/2.41,'',[(RECT,0,0.9)]),
(9.97,12.14,0,4.3,2.4/2.17,'',[(RECT,0.2,1.0)]),
(12.14,16.13,0,6.7,9.0/3.99,'',[(TXT,0.0,0.6)]),
(16.13,18.36,0,15.7,2.6/2.23,'',[(ARR,0.3,1.1)]),
(18.36,20.30,0,21.0,3.0/1.94,'',[(MENU,0,0.8),(EXP,1.0,1.94)]),
(20.30,22.51,0,24.0,4.0/2.21,DLG,[(PNG,1.2,2.21)]),
(22.51,24.61,0,28.0,1.0,DLG,[]),
(24.61,29.87,1,0.5,7.4/5.26,PRC,[(FREE,0.4,1.9),(ONE,2.0,5.26)]),
(29.87,34.28,0,0.3,2.1/4.41,'',[(WARN,0.8,4.41)]),
(34.28,40.24,1,9.6,8.4/5.96,PRC,[(PRICE,1.2,4.0),(CLOUD,4.2,5.96)]),
(40.24,43.60,0,44.5,2.83/3.36,DLG,[])]
src=[R1,R2]; lst=[]
for i,(a,b,s_,ss,sp,crop,bx) in enumerate(segs):
    d=b-a; srcdur=d*sp
    f=(crop+',' if crop else '')+f"setpts=(PTS-STARTPTS)/{sp:.4f},fps=30"
    for spec,t0,t1 in bx: f+=f",drawbox={spec}:color=0xEBD269@1:t=10:enable='between(t,{t0},{t1})'"
    f+=",setsar=1"
    o=f"seg{i:02d}.mp4"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{ss}','-t',f'{srcdur+0.2:.3f}','-i',src[s_],'-vf',f,'-t',f'{d:.3f}','-an','-c:v','libx264','-preset','veryfast','-crf','14','-r','30',o],check=True)
    lst.append(o)
open('segs.txt','w').write(''.join(f"file '{o}'\n" for o in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','segs.txt','-c','copy','body.mp4'],check=True)
dur=43.6+2.567
fc=f"[0:v]ass=reel.ass:fontsdir={FONTS},setsar=1[m];[1:v]setsar=1,fps=30[o];[m][o]concat=n=2:v=1:a=0,fps=30,format=yuv420p[v];[2:a]apad=whole_dur={dur:.3f}[au]"
subprocess.run(['ffmpeg','-v','error','-y','-i','body.mp4','-i','outro.mp4','-i',VO,'-filter_complex',fc,'-map','[v]','-map','[au]','-t',f'{dur:.3f}','-c:v','libx264','-preset','veryfast','-crf','19','-r','30','-c:a','aac','-b:a','160k','-ar','44100','-movflags','+faststart','reel-excalidraw-floorplan.mp4'],check=True)
