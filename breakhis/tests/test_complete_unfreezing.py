"""Run from breakhis/: python3 -m unittest discover -s tests -v."""
import unittest

import torch

from src.models import build_model
from src.unfreezing import complete_backbone_stages, keep_frozen_modules_in_eval


class CompleteUnfreezingTests(unittest.TestCase):
    def test_every_missing_architecture_opens_all_parameters(self):
        torch.set_num_threads(2)
        for name in ("resnet50", "swin_tiny", "deit3_small", "maxvit_tiny", "convnextv2_tiny"):
            with self.subTest(backbone=name):
                model, _ = build_model(name, 2, pretrained=False)
                groups = complete_backbone_stages(model, name)
                self.assertEqual(len(groups), 4)
                flattened = [id(p) for group in groups for p in group["params"]]
                self.assertEqual(len(flattened), len(set(flattened)))
                self.assertEqual(set(flattened), {id(p) for p in model.backbone.parameters()})
                for p in model.backbone.parameters():
                    p.requires_grad = False
                opened = set()
                for group in reversed(groups):
                    for p in group["params"]:
                        p.requires_grad = True
                        opened.add(id(p))
                    self.assertEqual({id(p) for p in model.backbone.parameters() if p.requires_grad}, opened)
                self.assertTrue(all(p.requires_grad for p in model.parameters()))

    def test_resnet_partial_training_preserves_frozen_weights_and_bn(self):
        torch.set_num_threads(2)
        model, _ = build_model("resnet50", 2, pretrained=False)
        groups = complete_backbone_stages(model, "resnet50")
        for p in model.backbone.parameters():
            p.requires_grad = False
        for p in groups[-1]["params"]:
            p.requires_grad = True
        model.train()
        keep_frozen_modules_in_eval(model)
        self.assertFalse(model.backbone.bn1.training)
        self.assertTrue(model.backbone.layer4.training)
        before_mean = model.backbone.bn1.running_mean.clone()
        before_weight = model.backbone.conv1.weight.detach().clone()
        before_head = model.head.weight.detach().clone()
        optimizer = torch.optim.SGD([p for p in model.parameters() if p.requires_grad], lr=0.01)
        loss = torch.nn.functional.cross_entropy(model(torch.randn(2, 3, 64, 64)), torch.tensor([0, 1]))
        loss.backward()
        self.assertIsNone(model.backbone.conv1.weight.grad)
        self.assertIsNotNone(model.backbone.layer4[-1].conv3.weight.grad)
        optimizer.step()
        torch.testing.assert_close(model.backbone.bn1.running_mean, before_mean, rtol=0, atol=0)
        torch.testing.assert_close(model.backbone.conv1.weight, before_weight, rtol=0, atol=0)
        self.assertFalse(torch.equal(model.head.weight, before_head))


if __name__ == "__main__":
    unittest.main()
