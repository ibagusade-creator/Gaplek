import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
for r in csv.reader(open(E('~/mw_idx.csv'))):
    if r[0]=='4b91a993':
        f.seek((base[int(r[1])]+int(r[2]))*2048+182992+16+8)
        print('arsip14:',re.findall(rb'[ -~]{8,}',f.read(300)))
    if len(r)>4 and r[4].lower().startswith('0003a100') and int(r[3])>200000:
        f.seek((base[int(r[1])]+int(r[2]))*2048);print(r[0],r[3],f.read(48).hex())
