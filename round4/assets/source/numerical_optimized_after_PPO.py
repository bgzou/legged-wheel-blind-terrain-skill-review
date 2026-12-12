"""Fail before corrupting rollout storage or applying a nonfinite optimizer step."""
from pathlib import Path
import torch

class FiniteGuard:
    def __init__(self,out):
        self.out=Path(out); self.captured=False

    def check(self,phase,values,context=None):
        groups={}
        for name,value in values.items():
            if isinstance(value,torch.Tensor):groups.setdefault(value.device,[]).append((name,value))
        bad_names=set()
        for items in groups.values():
            flags=torch.stack([torch.isfinite(value).all() for _,value in items])
            # Exactly one host synchronization per device on the healthy path.
            if bool(flags.all()):continue
            bad_names.update(name for (name,_),ok in zip(items,flags.detach().cpu().tolist()) if not ok)
        bad=[name for name in values if name in bad_names]
        if not bad: return
        if not self.captured:
            self.captured=True
            data={name:value.detach().cpu() for name,value in values.items() if isinstance(value,torch.Tensor)}
            torch.save({'phase':phase,'bad':bad,'tensors':data,'context':context},self.out/'first_nonfinite.pt')
            (self.out/'first_nonfinite.txt').write_text(f'{phase}\n'+ '\n'.join(bad))
        raise FloatingPointError(f'{phase}: nonfinite {bad[:8]}')

    def attach_optimizer(self,optimizer):
        def before_step(opt,args,kwargs):
            values={}
            for group_id,group in enumerate(opt.param_groups):
                for param_id,p in enumerate(group['params']):
                    name=f'group{group_id}.param{param_id}'
                    values[name]=p
                    if p.grad is not None: values[name+'.grad']=p.grad
            self.check('optimizer_pre_step',values)
        return optimizer.register_step_pre_hook(before_step)
