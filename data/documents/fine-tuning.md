# Fine-tuning language models

Fine-tuning continues training a pre-trained model on a smaller, task-specific dataset so that it adopts a particular style, format, or skill.

Fine-tuning is good at changing how a model behaves (tone, output format, domain vocabulary) but is a poor way to add frequently changing facts, because every update needs another training run.

Parameter-efficient methods such as LoRA train only a small number of extra weights, which makes fine-tuning cheaper and faster than updating the whole model.
