#!/usr/bin/env python3
"""Measure parameter counts/topology without downloading weights or training.

Metadata in saved checkpoints is compared with the instantiated model. Missing
historical checkpoints remain explicitly marked as reference reconstructions.
"""
import ast
import gc
import json
import sys
from pathlib import Path
import pandas as pd
import torch
import timm

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'breakhis'))
from src.models import build_model,BreakHisClassifier
from src.unfreezing import complete_backbone_stages
from report_results import load_runs

ORDER=['resnet50','convnext_tiny','caformer_s18','eva02_tiny','swin_tiny','deit3_small','maxvit_tiny','convnextv2_tiny','mobilenetv4_medium']

def count(model):return sum(p.numel() for p in model.parameters())


def main():
    torch.set_num_threads(2)
    runs=load_runs()
    tree=ast.parse((ROOT/'breakhis/src/gradual_train.py').read_text())
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_get_backbone_stages')
    ns={'BreakHisClassifier':BreakHisClassifier}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'legacy_stage_partition','exec'),ns)
    records=[];phases=[]
    for name in ORDER:
        model,spec=build_model(name,2,pretrained=False)
        body=model.backbone
        params={k:v for k,v in model.named_parameters()}
        expected=model.state_dict()
        checkpoints=[]
        for strategy in ['warmup','gradual']:
            if (strategy,name) not in runs:continue
            folder=runs[strategy,name]['folder']
            for path in sorted(folder.glob('best*.pt')):
                raw=torch.load(path,map_location='meta',weights_only=True,mmap=True)
                state=raw.get('state_dict',raw)
                missing=sorted(set(expected)-set(state));extra=sorted(set(state)-set(expected))
                wrong=[k for k in set(expected)&set(state) if tuple(expected[k].shape)!=tuple(state[k].shape)]
                matched=not(missing or extra or wrong)
                checkpoints.append({'strategy':strategy,'path':str(path.relative_to(ROOT)),
                    'keys_and_shapes_match':matched,'missing_keys':missing,'extra_keys':extra,'shape_mismatches':wrong,
                    'parameter_count_by_model_keys':sum(state[k].numel() for k in params if k in state),
                    'state_tensor_elements_including_buffers':sum(t.numel() for t in state.values() if torch.is_tensor(t))})
                del raw,state
        stages=[]
        for key,sub in body.named_children():
            item={'name':key,'type':type(sub).__name__,'params':count(sub)}
            if key in ['stages','layers','blocks']:
                item['items']=[]
                for i,child in enumerate(sub):
                    blocks=getattr(child,'blocks',None)
                    item['items'].append({'index':i,'type':type(child).__name__,
                        'depth':len(blocks) if blocks is not None else len(child) if isinstance(child,(torch.nn.Sequential,torch.nn.ModuleList)) else None,
                        'params':count(child)})
            stages.append(item)
        record={'model':name,'timm_name':spec.timm_name,'input_size':spec.input_size,
            'total_params':count(model),'backbone_params':count(body),'head_params':count(model.head),
            'feature_dim':model.head.in_features,'output_dim':model.head.out_features,
            'torch_version':torch.__version__,'timm_version':timm.__version__,
            'evidence':'checkpoint_keys_shapes_verified' if checkpoints and all(c['keys_and_shapes_match'] for c in checkpoints) else 'reference_reconstruction' if not checkpoints else 'checkpoint_mismatch',
            'checkpoints':checkpoints,'modules':stages}
        if (runs.get(('gradual',name)) is not None):
            r=runs['gradual',name]
            groups=complete_backbone_stages(model,name) if r['version']=='complete_v1' else ns['_get_backbone_stages'](model,name)
            schedule=json.loads((r['folder']/'unfreeze_schedule.json').read_text())
            for step in schedule:
                ids={id(p) for idx in step['unfrozen_stages'] for p in groups[idx]['params']}
                open_backbone=sum(p.numel() for p in body.parameters() if id(p) in ids)
                phases.append({'model':name,'version':r['version'],'start_epoch':step['start_epoch'],'end_epoch':step['end_epoch'],
                    'label':step['label'],'trainable_head_params':count(model.head),'trainable_backbone_params':open_backbone,
                    'trainable_total_params':open_backbone+count(model.head),'frozen_backbone_params':count(body)-open_backbone,
                    'total_params':count(model)})
        records.append(record)
        print(name,record['total_params'],record['feature_dim'],record['evidence'],flush=True)
        del model,body,expected,params
        gc.collect()
    out=HERE/'bang_so_lieu';out.mkdir(exist_ok=True)
    (out/'kiem_ke_kien_truc.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pd.DataFrame([{k:v for k,v in row.items() if k not in ['modules','checkpoints']} for row in records]).to_csv(out/'so_tham_so_9_mo_hinh.csv',index=False)
    pd.DataFrame(phases).to_csv(out/'tham_so_theo_pha_gradual.csv',index=False)

if __name__=='__main__':main()
