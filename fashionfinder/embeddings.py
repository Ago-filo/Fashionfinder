"""Optional local FashionCLIP inference on CPU, without paid APIs."""

class FashionSimilarity:
    def __init__(self):
        import torch
        from transformers import CLIPModel, CLIPProcessor
        self.torch = torch
        name = "Marqo/marqo-fashionCLIP"
        self.processor = CLIPProcessor.from_pretrained(name)
        self.model = CLIPModel.from_pretrained(name).eval().to("cpu")

    def encode(self, images):
        inputs = self.processor(images=[im.convert("RGB") for im in images], return_tensors="pt")
        with self.torch.inference_mode():
            output = self.model.get_image_features(**inputs)
            if not isinstance(output, self.torch.Tensor):
                output = output.pooler_output
            return self.torch.nn.functional.normalize(output, dim=-1)

    def compare_encoded(self, ref, candidates):
        if not candidates:
            return []
        scores = []
        for start in range(0, len(candidates), 4):
            vectors = self.encode(candidates[start:start+4])
            scores.extend((vectors @ ref.T).flatten().clamp(0,1).mul(100).tolist())
        return scores

    def compare(self, reference, candidates):
        return self.compare_encoded(self.encode([reference]), candidates)
