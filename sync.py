import subprocess,re
ch='part-04-consistency-and-execution/20-quantum-execution.md'
m='complete-manuscript.md'
# 1. extra edits in chapter
c=open(ch).read()
def rep(s,a,b):
    assert s.count(a)==1,a[:40]
    return s.replace(a,b)
c=rep(c,"space A decides, the others replay](../figures","space A decides, the others apply its transfer groups](../figures")
c=rep(c,"the coordinator corrects any early result per transaction.","the space coordinator corrects any early result.")
c=rep(c,"The primary's space coordinator answers a caller only after every live space has returned that item. So an answered order is held by every live space, and the new primary already has it. A space that does not return in time sits out that item and is corrected when it answers.","The primary's space coordinator answers a caller with success only when at least one other space holds the round; otherwise the answer is \"in doubt\". So an answered order is held by at least one space besides the primary, and the successor catches up from that space before it serves. A space that does not return in time sits out that item and is corrected when it answers.")
c=rep(c,"B2 holds every answered order it did not sit out, and answers a retry from the answer it kept.","B2 first catches up from a space that holds every answered order, then serves, and answers a retry from the answer it kept.")
open(ch,'w').write(c)
# 2. mirror chapter diff into manuscript
old=subprocess.check_output(['git','show','origin/main:book/en/'+ch],text=True).split('\n')
new=c.split('\n')
import difflib
mt=open(m).read()
sm=difflib.SequenceMatcher(None,old,new,autojunk=False)
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag=='equal': continue
    assert tag=='replace' and i2-i1==j2-j1,(tag,i1,i2)
    for a,b in zip(old[i1:i2],new[j1:j2]):
        a=a.replace('(../figures','(figures'); b=b.replace('(../figures','(figures')
        assert mt.count(a)==1,a[:60]
        mt=mt.replace(a,b)
open(m,'w').write(mt)
