# Topic 20, stack and possibility

Sheet line, read from the capstone xlsx:

`20 | Manufacturing | AI Electronics Quality Inspection System | Manual quality checking in factories is slow | Computer Vision, Deep Learning`

This file is a first pass. The pages below were opened. No model was trained, and no dataset zip was downloaded.

## Two stacks that already exist

**Named defect boxes.** [DeepPCB](https://github.com/tangsanli5201/DeepPCB) (570 stars). 1,500 pairs. Each pair is a clean template and a 640×640 tested crop from a line-scan camera, about 48 pixels per millimetre. Six classes: open, short, mousebite, spur, pin hole, spurious copper. 1,000 images for training. Boxes are `x1,y1,x2,y2,type`. The authors say some defects were drawn in by hand, about 3 to 12 defects per crop, because real boards had too few. Their own model reports 98.6% mAP and 98.2% F-score. A hit counts at IoU 0.33, which is a loose box. That number is theirs, on their crops. It does not transfer to a phone photo. The README says research use only. The GitHub license field is MIT. Treat the images as research-only anyway, because that is what the authors wrote.

**A heatmap, no defect names.** [MVTec AD](https://www.mvtec.com/research-teaching/datasets/mvtec-ad). More than 5,000 images, 15 object and texture categories. You train on defect-free photos only. The test set has defects plus clean images, with pixel masks. License is CC BY-NC-SA 4.0. Not for commercial use. A student capstone is inside that. Do not ship it in a product.

The training library is [Anomalib](https://github.com/open-edge-platform/anomalib), Apache-2.0, about 6.5k stars, still updated. PatchCore, PaDiM and EfficientAD are in the library. The documented command is `anomalib train --model Patchcore --data anomalib.data.MVTecAD`. Their own note: automatic download of MVTec is temporarily off, so the zip has to be fetched from MVTec and pointed at. Anomalib Studio is a camera UI and is marked pre-release. Do not depend on it.

**What not to copy.** GitHub search for "PCB defect detection" is full of YOLO course projects. The largest of those, Tiny-Defect-Detection-for-PCB, has 534 stars and no license on the repo record. Several others also have no license. A missing license is not permission. Do not put their reported accuracy on a slide.

## What a phone demo actually is

DeepPCB images are binary, registered, top-down crops. MVTec images are studio photos of one object per category. Neither is a hand holding a phone over a Samsung board in room light. A model that is right on those test sets can be wrong on that photo. That is the same kind of miss as a new signer. It is easier to close, because you can shoot the photos yourself.

The sheet's problem is a slow factory check. A laptop demo is not a production line. Do not claim line speed. The 62 FPS figure is the DeepPCB authors' own model.

## Scores

| Question | Out of 100 | Why |
|---|---|---|
| Researched | **55** | The dataset pages and the library were opened. Nothing was trained. |
| Already works, on their images | **70** | The code and the labeled crops exist. We did not run them. |
| Possible, as a capstone, if you photograph one board | **75** | Five obvious classes, two phones, one phone held out. The 80% figure from the earlier note was a target, not a result. |
| Possible, downloaded images only, judge holds a real part | **40** | The test photo is a different camera and a different object. |
| Possible, as a factory replacement | **15** | No line, no controlled light, no agreement with a factory on what a defect is. |

## Against topic 8

Topic 8 needs a signer and a licence on the clips. Topic 20 needs neither for a first demo. The failure mode is the camera, not the language. A honest #20 is one board, boxes or a heatmap, a held-out phone, and one miss you show on purpose. It is more buildable than open ISL translation. It is not more buildable than the counter that already answered on their public pages.
