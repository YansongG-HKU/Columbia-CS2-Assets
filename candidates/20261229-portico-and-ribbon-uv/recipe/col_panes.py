from campus_panes import *
import havemeyer
def change(d,out,k):
    if k=='Columbia/HavemeyerHall':havemeyer.change(d,out)
    else:edit(d,out,k,28,72)
if __name__=='__main__':
 d,out=map(P,sys.argv[1:3])
 for k in ['Columbia/HavemeyerHall','Columbia/SchermerhornHall']:change(d,out,k)
