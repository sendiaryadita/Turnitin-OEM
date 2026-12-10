---
tags:
- sentence-transformers
- cross-encoder
- reranker
- generated_from_trainer
- dataset_size:3112
- loss:BinaryCrossEntropyLoss
pipeline_tag: text-ranking
library_name: sentence-transformers
---

# CrossEncoder

This is a [Cross Encoder](https://www.sbert.net/docs/cross_encoder/usage/usage.html) model trained using the [sentence-transformers](https://www.SBERT.net) library. It computes scores for pairs of texts, which can be used for text reranking and semantic search.

## Model Details

### Model Description
- **Model Type:** Cross Encoder
<!-- - **Base model:** [Unknown](https://huggingface.co/unknown) -->
- **Maximum Sequence Length:** 256 tokens
- **Number of Output Labels:** 1 label
- **Supported Modality:** Text
<!-- - **Training Dataset:** Unknown -->
<!-- - **Language:** Unknown -->
<!-- - **License:** Unknown -->

### Model Sources

- **Documentation:** [Sentence Transformers Documentation](https://sbert.net)
- **Documentation:** [Cross Encoder Documentation](https://www.sbert.net/docs/cross_encoder/usage/usage.html)
- **Repository:** [Sentence Transformers on GitHub](https://github.com/huggingface/sentence-transformers)
- **Hugging Face:** [Cross Encoders on Hugging Face](https://huggingface.co/models?library=sentence-transformers&other=cross-encoder)

### Full Model Architecture

```
CrossEncoder(
  (0): Transformer({'transformer_task': 'sequence-classification', 'modality_config': {'text': {'method': 'forward', 'method_output_name': 'logits'}}, 'module_output_name': 'scores', 'architecture': 'BertForSequenceClassification'})
)
```

## Usage

### Direct Usage (Sentence Transformers)

First install the Sentence Transformers library:

```bash
pip install -U sentence-transformers
```

Then you can load this model and run inference.
```python
from sentence_transformers import CrossEncoder

# Download from the 🤗 Hub
model = CrossEncoder("cross_encoder_model_id")
# Get scores for pairs of inputs
pairs = [
    ['Analisis data survei siswa yang belum mencapai ketuntasan menunjukkan hubungan searah antara intensitas penyelenggaraan kelas remedial dan penguasaan konsep persamaan linear, tetapi arah kausalitas belum dapat dipastikan.', 'Kecenderungan peningkatan penguasaan konsep persamaan linear sejalan dengan intensitas penyelenggaraan kelas remedial pada siswa yang belum mencapai ketuntasan. Data survei belum cukup untuk menetapkan hubungan sebab-akibat.'],
    ['Hasil pengujian terkontrol pada akuntan perusahaan manufaktur memperlihatkan keunggulan kelompok dengan penggunaan klasifikasi biaya aktivitas dalam ketepatan pembebanan biaya dibandingkan kelompok tanpa perlakuan.', 'Dibandingkan tidak menerima perlakuan, memperoleh penggunaan klasifikasi biaya aktivitas pada akuntan perusahaan manufaktur berkaitan dengan hasil ketepatan pembebanan biaya yang lebih tinggi pada uji terkontrol.'],
    ['Hasil eksperimen terhadap kelompok usaha kampung mengindikasikan penurunan kepercayaan antaranggota pada penerima penguatan koperasi warga relatif terhadap kelompok tanpa perlakuan.', 'Pada kelompok usaha kampung, kelompok yang diberi penguatan koperasi warga mempunyai kepercayaan antaranggota lebih tinggi daripada kelompok kontrol.'],
    ['Dalam survei terhadap perawat baru di ruang rawat inap, intensitas pelatihan komunikasi terapeutik berkorelasi positif dengan kejelasan interaksi dengan pasien. Temuan ini tidak membuktikan sebab-akibat.', 'Analisis survei perawat baru di ruang rawat inap tidak menemukan hubungan antara intensitas pelatihan komunikasi terapeutik dan kejelasan interaksi dengan pasien.'],
    ['Dalam survei terhadap siswa yang belum mencapai ketuntasan, intensitas penyelenggaraan kelas remedial berkorelasi positif dengan penguasaan konsep persamaan linear. Temuan ini tidak membuktikan sebab-akibat.', 'Survei siswa yang belum mencapai ketuntasan memperlihatkan bahwa intensitas penyelenggaraan kelas remedial dan penguasaan konsep persamaan linear bergerak searah, tanpa bukti bahwa variabel pertama menyebabkan variabel kedua.'],
]
scores = model.predict(pairs)
print(scores)
# [ 5.453   4.9158 -3.4149  0.9616  5.4233]

# Or rank different texts based on similarity to a single text
ranks = model.rank(
    'Analisis data survei siswa yang belum mencapai ketuntasan menunjukkan hubungan searah antara intensitas penyelenggaraan kelas remedial dan penguasaan konsep persamaan linear, tetapi arah kausalitas belum dapat dipastikan.',
    [
        'Kecenderungan peningkatan penguasaan konsep persamaan linear sejalan dengan intensitas penyelenggaraan kelas remedial pada siswa yang belum mencapai ketuntasan. Data survei belum cukup untuk menetapkan hubungan sebab-akibat.',
        'Dibandingkan tidak menerima perlakuan, memperoleh penggunaan klasifikasi biaya aktivitas pada akuntan perusahaan manufaktur berkaitan dengan hasil ketepatan pembebanan biaya yang lebih tinggi pada uji terkontrol.',
        'Pada kelompok usaha kampung, kelompok yang diberi penguatan koperasi warga mempunyai kepercayaan antaranggota lebih tinggi daripada kelompok kontrol.',
        'Analisis survei perawat baru di ruang rawat inap tidak menemukan hubungan antara intensitas pelatihan komunikasi terapeutik dan kejelasan interaksi dengan pasien.',
        'Survei siswa yang belum mencapai ketuntasan memperlihatkan bahwa intensitas penyelenggaraan kelas remedial dan penguasaan konsep persamaan linear bergerak searah, tanpa bukti bahwa variabel pertama menyebabkan variabel kedua.',
    ]
)
# [{'corpus_id': ..., 'score': ...}, {'corpus_id': ..., 'score': ...}, ...]
```

<!--
### Direct Usage (Transformers)

<details><summary>Click to see the direct usage in Transformers</summary>

</details>
-->

<!--
### Downstream Usage (Sentence Transformers)

You can finetune this model on your own dataset.

<details><summary>Click to expand</summary>

</details>
-->

<!--
### Out-of-Scope Use

*List how the model may foreseeably be misused and address what users ought not to do with the model.*
-->

<!--
## Bias, Risks and Limitations

*What are the known or foreseeable issues stemming from this model? You could also flag here known failure cases or weaknesses of the model.*
-->

<!--
### Recommendations

*What are recommendations with respect to the foreseeable issues? For example, filtering explicit content.*
-->

## Training Details

### Training Dataset

#### Unnamed Dataset

* Size: 3,112 training samples
* Columns: <code>text_a</code>, <code>text_b</code>, and <code>label</code>
* Approximate statistics based on the first 100 samples:
  |          | text_a                                                                             | text_b                                                                             | label                                                          |
  |:---------|:-----------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------|:---------------------------------------------------------------|
  | type     | string                                                                             | string                                                                             | float                                                          |
  | modality | text                                                                               | text                                                                               |                                                                |
  | details  | <ul><li>min: 31 tokens</li><li>mean: 75.61 tokens</li><li>max: 95 tokens</li></ul> | <ul><li>min: 32 tokens</li><li>mean: 69.51 tokens</li><li>max: 88 tokens</li></ul> | <ul><li>min: 0.0</li><li>mean: 0.51</li><li>max: 1.0</li></ul> |
* Samples:
  | text_a                                                                                                                                                                                                                                                                       | text_b                                                                                                                                                                                                                      | label            |
  |:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------|
  | <code>Pengukuran terhadap warga lingkungan tropis memperlihatkan kenaikan keteraturan pemeriksaan tempat penampungan air sesudah penyuluhan pencegahan demam berdarah; tanpa kelompok kontrol, peningkatan ini belum dapat diatribusikan pada program.</code>                | <code>Kenaikan pra-pasca dalam keteraturan pemeriksaan tempat penampungan air setelah penyuluhan pencegahan demam berdarah hanya diamati pada kader kesehatan di desa terpencil, bukan pada warga lingkungan tropis.</code> | <code>0.0</code> |
  | <code>Pada petani kacang tanah, kelompok yang memperoleh penerapan jarak tanam teratur memiliki ketersediaan cahaya antartanaman lebih rendah daripada kontrol dalam penelitian eksperimental.</code>                                                                        | <code>Penurunan ketersediaan cahaya antartanaman sesudah pemberian penerapan jarak tanam teratur diuji pada petani sayuran organik; penelitian itu tidak melibatkan petani kacang tanah.</code>                             | <code>0.0</code> |
  | <code>Pengamatan terhadap lini perakitan alat rumah tangga menemukan perbedaan jumlah barang setengah jadi antarkelompok: intensitas penerapan sistem tarik produksi tinggi berkaitan dengan nilai jumlah barang setengah jadi lebih besar, bukan bukti sebab-akibat.</code> | <code>Pada lini perakitan alat rumah tangga, kelompok dengan intensitas penerapan sistem tarik produksi tinggi dan rendah tidak berbeda dalam jumlah barang setengah jadi.</code>                                           | <code>0.0</code> |
* Loss: [<code>BinaryCrossEntropyLoss</code>](https://sbert.net/docs/package_reference/cross_encoder/losses.html#binarycrossentropyloss) with these parameters:
  ```json
  {
      "activation_fn": "torch.nn.modules.linear.Identity",
      "pos_weight": null
  }
  ```

### Evaluation Dataset

#### Unnamed Dataset

* Size: 384 evaluation samples
* Columns: <code>text_a</code>, <code>text_b</code>, and <code>label</code>
* Approximate statistics based on the first 100 samples:
  |          | text_a                                                                              | text_b                                                                             | label                                                         |
  |:---------|:------------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------|:--------------------------------------------------------------|
  | type     | string                                                                              | string                                                                             | float                                                         |
  | modality | text                                                                                | text                                                                               |                                                               |
  | details  | <ul><li>min: 63 tokens</li><li>mean: 78.05 tokens</li><li>max: 104 tokens</li></ul> | <ul><li>min: 51 tokens</li><li>mean: 70.59 tokens</li><li>max: 89 tokens</li></ul> | <ul><li>min: 0.0</li><li>mean: 0.5</li><li>max: 1.0</li></ul> |
* Samples:
  | text_a                                                                                                                                                                                                                                     | text_b                                                                                                                                                                                                                                        | label            |
  |:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------|
  | <code>Analisis data survei siswa yang belum mencapai ketuntasan menunjukkan hubungan searah antara intensitas penyelenggaraan kelas remedial dan penguasaan konsep persamaan linear, tetapi arah kausalitas belum dapat dipastikan.</code> | <code>Kecenderungan peningkatan penguasaan konsep persamaan linear sejalan dengan intensitas penyelenggaraan kelas remedial pada siswa yang belum mencapai ketuntasan. Data survei belum cukup untuk menetapkan hubungan sebab-akibat.</code> | <code>1.0</code> |
  | <code>Hasil pengujian terkontrol pada akuntan perusahaan manufaktur memperlihatkan keunggulan kelompok dengan penggunaan klasifikasi biaya aktivitas dalam ketepatan pembebanan biaya dibandingkan kelompok tanpa perlakuan.</code>        | <code>Dibandingkan tidak menerima perlakuan, memperoleh penggunaan klasifikasi biaya aktivitas pada akuntan perusahaan manufaktur berkaitan dengan hasil ketepatan pembebanan biaya yang lebih tinggi pada uji terkontrol.</code>             | <code>1.0</code> |
  | <code>Hasil eksperimen terhadap kelompok usaha kampung mengindikasikan penurunan kepercayaan antaranggota pada penerima penguatan koperasi warga relatif terhadap kelompok tanpa perlakuan.</code>                                         | <code>Pada kelompok usaha kampung, kelompok yang diberi penguatan koperasi warga mempunyai kepercayaan antaranggota lebih tinggi daripada kelompok kontrol.</code>                                                                            | <code>0.0</code> |
* Loss: [<code>BinaryCrossEntropyLoss</code>](https://sbert.net/docs/package_reference/cross_encoder/losses.html#binarycrossentropyloss) with these parameters:
  ```json
  {
      "activation_fn": "torch.nn.modules.linear.Identity",
      "pos_weight": null
  }
  ```

### Training Hyperparameters
#### Non-Default Hyperparameters

- `num_train_epochs`: 1
- `learning_rate`: 1e-05
- `warmup_steps`: 20
- `weight_decay`: 0.01
- `per_device_eval_batch_size`: 16

#### All Hyperparameters
<details><summary>Click to expand</summary>

- `per_device_train_batch_size`: 8
- `num_train_epochs`: 1
- `max_steps`: -1
- `learning_rate`: 1e-05
- `lr_scheduler_type`: linear
- `lr_scheduler_kwargs`: None
- `warmup_steps`: 20
- `optim`: adamw_torch_fused
- `optim_args`: None
- `weight_decay`: 0.01
- `adam_beta1`: 0.9
- `adam_beta2`: 0.999
- `adam_epsilon`: 1e-08
- `optim_target_modules`: None
- `gradient_accumulation_steps`: 1
- `average_tokens_across_devices`: True
- `max_grad_norm`: 1.0
- `label_smoothing_factor`: 0.0
- `bf16`: False
- `fp16`: False
- `bf16_full_eval`: False
- `fp16_full_eval`: False
- `tf32`: None
- `gradient_checkpointing`: False
- `gradient_checkpointing_kwargs`: None
- `torch_compile`: False
- `torch_compile_backend`: None
- `torch_compile_mode`: None
- `use_liger_kernel`: False
- `liger_kernel_config`: None
- `use_cache`: False
- `neftune_noise_alpha`: None
- `torch_empty_cache_steps`: None
- `auto_find_batch_size`: False
- `log_on_each_node`: True
- `logging_nan_inf_filter`: True
- `include_num_input_tokens_seen`: no
- `log_level`: passive
- `log_level_replica`: warning
- `disable_tqdm`: False
- `project`: huggingface
- `trackio_space_id`: None
- `trackio_bucket_id`: None
- `trackio_static_space_id`: None
- `per_device_eval_batch_size`: 16
- `prediction_loss_only`: True
- `eval_on_start`: False
- `eval_do_concat_batches`: True
- `eval_use_gather_object`: False
- `eval_accumulation_steps`: None
- `include_for_metrics`: []
- `batch_eval_metrics`: False
- `save_only_model`: False
- `save_on_each_node`: False
- `enable_jit_checkpoint`: False
- `push_to_hub`: False
- `hub_private_repo`: None
- `hub_model_id`: None
- `hub_strategy`: every_save
- `hub_always_push`: False
- `hub_revision`: None
- `load_best_model_at_end`: False
- `ignore_data_skip`: False
- `restore_callback_states_from_checkpoint`: False
- `full_determinism`: False
- `seed`: 42
- `data_seed`: None
- `use_cpu`: False
- `accelerator_config`: {'split_batches': False, 'dispatch_batches': None, 'even_batches': True, 'use_seedable_sampler': True, 'non_blocking': False, 'gradient_accumulation_kwargs': None}
- `parallelism_config`: None
- `dataloader_drop_last`: False
- `dataloader_num_workers`: 0
- `dataloader_pin_memory`: True
- `dataloader_persistent_workers`: False
- `dataloader_prefetch_factor`: None
- `dataloader_multiprocessing_context`: None
- `dataloader_in_order`: True
- `remove_unused_columns`: True
- `label_names`: None
- `train_sampling_strategy`: random
- `length_column_name`: length
- `ddp_find_unused_parameters`: None
- `ddp_bucket_cap_mb`: None
- `ddp_broadcast_buffers`: False
- `ddp_static_graph`: None
- `ddp_backend`: None
- `ddp_timeout`: 1800
- `fsdp`: None
- `fsdp_config`: None
- `deepspeed`: None
- `debug`: []
- `skip_memory_metrics`: True
- `do_predict`: False
- `resume_from_checkpoint`: None
- `local_rank`: -1
- `prompts`: None
- `batch_sampler`: batch_sampler
- `multi_dataset_batch_sampler`: proportional
- `router_mapping`: {}
- `learning_rate_mapping`: {}
- `warmup_ratio`: None

</details>

### Training Logs
| Epoch  | Step | Training Loss | Validation Loss |
|:------:|:----:|:-------------:|:---------------:|
| 0.0643 | 25   | 0.4383        | -               |
| 0.1285 | 50   | 0.5008        | -               |
| 0.1928 | 75   | 0.4197        | -               |
| 0.2571 | 100  | 0.4274        | -               |
| 0.3213 | 125  | 0.3671        | -               |
| 0.3856 | 150  | 0.3829        | -               |
| 0.4499 | 175  | 0.3003        | -               |
| 0.5141 | 200  | 0.2646        | -               |
| 0.5784 | 225  | 0.2602        | -               |
| 0.6427 | 250  | 0.2392        | -               |
| 0.7069 | 275  | 0.3263        | -               |
| 0.7712 | 300  | 0.2743        | -               |
| 0.8355 | 325  | 0.2252        | -               |
| 0.8997 | 350  | 0.2429        | -               |
| 0.9640 | 375  | 0.2547        | -               |
| 1.0    | 389  | -             | 0.2671          |


### Training Time
- **Training**: 7.9 minutes
- **Evaluation**: 17.9 seconds
- **Total**: 8.2 minutes

### Framework Versions
- Python: 3.13.0
- Sentence Transformers: 6.1.0
- Transformers: 5.17.0
- PyTorch: 2.14.0+cpu
- Accelerate: 1.15.0
- Datasets: 5.0.1
- Tokenizers: 0.23.2

## Additional Resources

- [Training and Finetuning Reranker Models with Sentence Transformers](https://huggingface.co/blog/train-reranker): the end-to-end guide for training or finetuning Cross Encoder (reranker) models.
- [Multimodal Embedding & Reranker Models with Sentence Transformers](https://huggingface.co/blog/multimodal-sentence-transformers): use text, image, audio, and video reranker models through the same API.
- [Training and Finetuning Multimodal Embedding & Reranker Models with Sentence Transformers](https://huggingface.co/blog/train-multimodal-sentence-transformers): training multimodal Cross Encoders.

## Citation

### BibTeX

#### Sentence Transformers
```bibtex
@inproceedings{reimers-2019-sentence-bert,
    title = "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks",
    author = "Reimers, Nils and Gurevych, Iryna",
    booktitle = "Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing",
    month = "11",
    year = "2019",
    publisher = "Association for Computational Linguistics",
    url = "https://arxiv.org/abs/1908.10084",
}
```

<!--
## Glossary

*Clearly define terms in order to be accessible across audiences.*
-->

<!--
## Model Card Authors

*Lists the people who create the model card, providing recognition and accountability for the detailed work that goes into its construction.*
-->

<!--
## Model Card Contact

*Provides a way for people who have updates to the Model Card, suggestions, or questions, to contact the Model Card authors.*
-->