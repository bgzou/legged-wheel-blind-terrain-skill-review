"""Restore window state and stratify a resized env population within terrain columns."""
import torch

def restore_window_curriculum(env,saved,previous_moves):
    terrain=env.scene.terrain;columns=terrain.cfg.terrain_generator.num_cols
    env.curriculum_window.load_state_dict(saved['window'])
    old_levels=saved['terrain_levels'].long().cpu();old_n=len(old_levels)
    old_types=saved.get('terrain_types')
    derived=old_types is None
    if derived:old_types=torch.div(torch.arange(old_n),old_n/columns,rounding_mode='floor').long()
    else:old_types=old_types.long().cpu()
    new_types=terrain.terrain_types.detach().cpu();index=torch.empty(env.num_envs,dtype=torch.long)
    for kind in range(columns):
        source=(old_types==kind).nonzero().flatten();dest=(new_types==kind).nonzero().flatten()
        if not len(dest):continue
        assert len(source)>0,(kind,'no source terrain column')
        index[dest]=source[torch.arange(len(dest))*len(source)//len(dest)]
    assert torch.equal(old_types[index],new_types)
    levels=old_levels[index].to(env.device)
    assert (levels>=0).all() and (levels<terrain.cfg.terrain_generator.num_rows).all()
    terrain.terrain_levels.copy_(levels)
    terrain.env_origins.copy_(terrain.terrain_origins[levels,terrain.terrain_types])
    env.curriculum_pending_level.copy_(saved['pending_level'][index].to(env.device))
    env.curriculum_moves=dict(saved.get('moves',previous_moves))
    env.curriculum_command_distance.zero_()
    return {'old_envs':old_n,'new_envs':env.num_envs,'column_preserved':True,
        'old_types_derived_from_importer_rule':derived,'pending_before_reset':int((env.curriculum_pending_level>=0).sum()),
        'level_histogram_before_reset':torch.bincount(levels,minlength=terrain.cfg.terrain_generator.num_rows).cpu().tolist(),
        'window_count_restored':env.curriculum_window.windows_total()}
