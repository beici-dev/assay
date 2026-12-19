# Demo paper: validation inflation

On {{experiment.n_samples.value:.0f}} samples, random {{experiment.folds.value:.0f}}-fold cross-validation gives AUC {{experiment.auc_random.value:.3f}}, while blocked cross-validation on {{experiment.block_km.value:.0f}} km (about {{experiment.block_deg.value:.1f}} deg) blocks gives AUC {{experiment.auc_blocked.value:.3f}}, an inflation of {{experiment.inflation.value:+.4f}}. The residual range is {{experiment.residual_range_km.value:.1f}} km.
