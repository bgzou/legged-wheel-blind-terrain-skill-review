"""Episode-based terrain windows, independent of simulator/optimizer iterations."""
import torch

class CurriculumWindows:
    def __init__(self,shape,device,min_episodes=128):
        self.minimum=min_episodes
        for name in ['count','total','success','promotions','shortfall','command_distance','net_distance','windows','stalls']:
            setattr(self,name,torch.zeros(shape,device=device))
        self.best_rate=torch.full(shape,-1.,device=device)
        self.frozen=torch.zeros(shape,dtype=torch.bool,device=device)

    def record(self,level,kind,success,shortfall,command_distance,net_distance):
        index=(level,kind); ones=torch.ones_like(command_distance)
        self.total.index_put_(index,ones,accumulate=True)
        ready=self.total[index]>=self.minimum
        up=ready&success&~self.frozen[index]
        down=ready&shortfall&~up&~self.frozen[index]
        for name,values in [('count',ones),('success',success.float()),('promotions',up.float()),
            ('shortfall',shortfall.float()),('command_distance',command_distance),('net_distance',net_distance)]:
            getattr(self,name).index_put_(index,values,accumulate=True)
        closed=[]
        for lv,ty in (self.count>=self.minimum).nonzero().tolist():
            cell=(lv,ty); count=float(self.count[cell]); rate=float(self.success[cell]/count)
            previous=float(self.best_rate[cell]); promotions=int(self.promotions[cell])
            improved=rate>previous+1e-6 or promotions>0
            self.stalls[cell]=0 if improved else self.stalls[cell]+1
            was_frozen=bool(self.frozen[cell]); self.frozen[cell]=self.stalls[cell]>=3
            self.best_rate[cell]=max(previous,rate); self.windows[cell]+=1
            closed.append({'level':lv,'type':ty,'window':int(self.windows[cell]),'episodes':int(count),
                'total_episodes':int(self.total[cell]),'successes':int(self.success[cell]),'success_rate':rate,
                'previous_best_success_rate':None if previous<0 else previous,'promotions':promotions,
                'shortfall_episodes':int(self.shortfall[cell]),'mean_command_distance_m':float(self.command_distance[cell]/count),
                'mean_net_distance_m':float(self.net_distance[cell]/count),'progress':improved,
                'stagnant_windows':int(self.stalls[cell]),'frozen':bool(self.frozen[cell]),'was_frozen':was_frozen,
                'reason':'first_window_baseline' if previous<0 else ('promotion_or_success_rate_improved' if improved else 'no_rate_improvement_or_promotion')})
            for name in ['count','success','promotions','shortfall','command_distance','net_distance']: getattr(self,name)[cell]=0
        return up,down,closed
