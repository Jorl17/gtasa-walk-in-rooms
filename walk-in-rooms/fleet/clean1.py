import struct,os,shutil,glob,sys,re
K='REPOSITORY/walk-in-rooms/out/_efficiency/radio_crash/'; os.makedirs(K,exist_ok=True)
for f in sorted(glob.glob('C:/Path/To/Builds/CrashDumps/gta_sa.exe.*.dmp')):
    b=open(f,'rb'); h=b.read(32); n,rva=struct.unpack_from('<II',h,8); b.seek(rva); d=b.read(12*n); mods=[]; mem=[]; ctx=None; tid=None
    for i in range(n):
        t,s,r=struct.unpack_from('<III',d,12*i); b.seek(r)
        if t==6: x=b.read(s); tid=struct.unpack_from('<I',x,0)[0]; cs,cr=struct.unpack_from('<II',x,160); b.seek(cr); ctx=b.read(cs)
        if t==4:
            c=struct.unpack('<I',b.read(4))[0]; m=b.read(108*c); mods=[(struct.unpack_from('<QI',m,108*k),struct.unpack_from('<I',m,108*k+20)[0]) for k in range(c)]
        if t==9:
            c,base=struct.unpack('<QQ',b.read(16)); q=b.read(16*c); o=base
            for k in range(c):
                a,z=struct.unpack_from('<QQ',q,16*k); mem.append((a,z,o)); o+=z
        if t==5:
            c=struct.unpack('<I',b.read(4))[0]; q=b.read(16*c); mem+=[(struct.unpack_from('<Q',q,16*k)[0],)+struct.unpack_from('<II',q,16*k+8) for k in range(c)]
    names=[]
    for (a,z),q in mods: b.seek(q); l=struct.unpack('<I',b.read(4))[0]; names.append((a,z,b.read(l).decode('utf-16le').split('\\')[-1]))
    regs=dict(zip('edi esi ebx edx ecx eax ebp eip cs efl esp'.split(),struct.unpack_from('<11I',ctx,0x9c))); out=['%s thread %s '%(os.path.basename(f),tid)+' '.join('%s=%x'%r for r in regs.items())]
    e=regs['esp']
    for a,z,o in mem:
        if a<=e<a+z:
            b.seek(o+e-a); s=b.read(min(0x3000,a+z-e))
            for k in range(0,len(s)-3,4):
                v=struct.unpack_from('<I',s,k)[0]
                for A,Z,N in names:
                    if A<=v<A+Z: out.append('esp+%04x %08x %s+%X'%(k,v,N,v-A))
            break
    open(K+os.path.basename(f)+'.txt','w').write('\n'.join(out)); print(out[0]); print('\n'.join(out[1:22])); b.close()
    assert len(out)>5,'keep the dump'
    os.remove(f)
E='REPOSITORY/walk-in-rooms/out/_efficiency/'; O='C:/Path/To/Builds/OwnBuilds/'
T=[E+'package_'+v for v in ('0.10.0','0.11.0','0.11.1','0.12.0','0.12.1','0.13.0','0.13.1','0.13.3_part_1802','0.13.3_old_1733')]+[E+'v070']+[O+'rooms-'+v for v in ('0.11.1','0.12.0','0.13.0','0.13.1')]
for t in T:
    if not os.path.isdir(t): continue
    link=[os.path.join(r,x) for r,ds,fs in os.walk(t) for x in ds+fs if os.lstat(os.path.join(r,x)).st_file_attributes&0x400]
    top=os.lstat(t).st_file_attributes&0x400
    if link or top: print('LINKS, left alone',t,link[:3]); continue
    print('delete',t,sorted(os.listdir(t))[:6]); shutil.rmtree(t)
