import sqlite3,json,collections,numpy as np
c=sqlite3.connect('banco.sqlite'); D=collections.defaultdict(dict); P={}
for p,sw,v,r in c.execute("select params,software,variante,resultado from execucoes e join casos c on c.id=e.caso_id where camada='CP' and status='ok'"):
    p=json.loads(p); r=json.loads(r); k=(p['tipo'],p.get('z_rel'),p.get('razao'),p['beta'],p['na']['hw_rel'] if p['na'] else None); P[k]=p
    if sw=='plaxis2d': D[k][v]=r['FS']
    else:
        t='_t' if p.get('trinca') else ''
        for m,x in r['metodos'].items():
            fs=x['FS'] if x['FS']>0 else np.nan
            s={'spencer':'sp','gle/morgenstern-price':'mp','bishop simplified':'bi'}.get(m)
            if s: D[k][f'{v[3:]}_{s}{t}']=fs
mn=lambda d,a:np.nanmin([d.get(a,np.nan),d.get(a+'_t',np.nan)])
for k,d in D.items():
    d['C']=mn(d,'circ_sp'); d['CB']=mn(d,'circ_bi'); d['CM']=mn(d,'circ_mp'); d['NS']=mn(d,'nc_spencer_sp'); d['NG']=mn(d,'nc_gle_mp'); d['SA']=d.get('nc_sa_sp_t',np.nan)
print('tipo z r b na | px_psi0 psiphi | circ bishop, spencer | nc sp | nc gle | SA  (% sobre psiphi)')
f=lambda a,b:100*(a/b-1)
for k in sorted(D,key=lambda k:(k[0],str(k[1]),str(k[2]),k[3],str(k[4]))):
    d=D[k]; q=d['psiphi']; print(*k,'| %.3f %.3f | %+.1f %+.1f | %+.1f | %+.1f | %+.1f'%(d['psi0'],q,f(d['CB'],q),f(d['C'],q),f(d['NS'],q),f(d['NG'],q),f(d['SA'],q)), '| sp sem/tr %.3f %.3f'%(d['nc_spencer_sp'],d['nc_spencer_sp_t']))
def st(n,v): v=np.array(v,float); print(n,'n',np.isfinite(v).sum(),'med %.1f [%.1f; %.1f] <=5%%: %.0f%%'%(np.nanmedian(v),np.nanmin(v),np.nanmax(v),100*np.nanmean(abs(v)<=5)))
L=[k for k in D if k[0]!='controle']; K=[k for k in D if k[0]=='controle']
print('crit1 controle nc_sp_t/circ_sp_t',[round(f(D[k]['nc_spencer_sp_t'],D[k]['circ_sp_t']),1) for k in K],'sem',[round(f(D[k]['nc_spencer_sp'],D[k]['circ_sp']),1) for k in K],'gle',[round(f(D[k]['nc_gle_mp_t'],D[k]['circ_mp_t']),1) for k in K])
for a,b in(('NS','C'),('NG','CM'),('SA','C')): v=[f(D[k][a],D[k][b]) for k in L]; print('crit2',a,'> circ+1%:',sum(x>1 for x in v),'de',len(v),'max %.1f'%np.nanmax(v)); st(' '+a+'/'+b,v)
for g in ('todos','camada_fraca','forte_sobre_fraco','fraco_sobre_forte','tropical'):
    S=[k for k in L if g in('todos',k[0])]; print('==',g,len(S))
    for a in('CB','C','NS','NG','SA'): st('  '+a+'/psiphi',[f(D[k][a],D[k]['psiphi']) for k in S])
    st('  psiphi/psi0',[f(D[k]['psiphi'],D[k]['psi0']) for k in S])
