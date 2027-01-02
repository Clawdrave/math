# small real networks on a+b mod 97 (one-hot inputs, one hidden layer, squared units), many training fractions at once
import torch,time
d='cuda';p=97;torch.manual_seed(0);T=time.time()
fr=[.03,.06,.1,.15,.2,.25,.3,.35,.4,.5];rep=3;F=[f for f in fr for _ in range(rep)];B=len(F);H=256
a=torch.arange(p,device=d).repeat_interleave(p);b=torch.arange(p,device=d).repeat(p);y=(a+b)%p;N=p*p
M=torch.stack([(torch.rand(N,device=d).argsort().argsort()<round(f*N)) for f in F]).float()
U=torch.nn.Parameter(torch.randn(B,p,H,device=d)*.02*5);V=torch.nn.Parameter(torch.randn(B,p,H,device=d)*.1);W=torch.nn.Parameter(torch.randn(B,H,p,device=d)*.1)
op=torch.optim.AdamW([U,V,W],lr=5e-3,weight_decay=1.0,betas=(.9,.98));best=torch.zeros(B,device=d)
it=0
while time.time()-T<75:
    h=(U[:,:,None,:]+V[:,None,:,:]).reshape(B,N,H)**2; o=torch.bmm(h,W)
    l=torch.nn.functional.cross_entropy(o.transpose(1,2),y.expand(B,N),reduction='none')
    (((l*M).sum(1)/M.sum(1)).sum()).backward();op.step();op.zero_grad();it+=1
    if it%50==0:
        with torch.no_grad():
            c=(o.argmax(2)==y).float();te=(c*(1-M)).sum(1)/(1-M).sum(1);best=torch.maximum(best,te);tr=(c*M).sum(1)/M.sum(1)
print('steps',it)
for i,f in enumerate(fr):print(f, 'm/p=%.2f'%(f*p),'train',[round(x,3) for x in tr[i*rep:i*rep+rep].tolist()],'best test',[round(x,3) for x in best[i*rep:i*rep+rep].tolist()])
