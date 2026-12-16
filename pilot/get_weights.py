"""Download MuseTalk weights (same list as upstream download_weights.sh) and fail loudly."""
import os, shutil, subprocess, sys, urllib.request
from huggingface_hub import hf_hub_download
M = sys.argv[1] + "/models"
FILES = [("TMElyralab/MuseTalk", "", ["musetalk/musetalk.json", "musetalkV15/musetalk.json", "musetalkV15/unet.pth"]),
         ("stabilityai/sd-vae-ft-mse", "sd-vae", ["config.json", "diffusion_pytorch_model.bin"]),
         ("openai/whisper-tiny", "whisper", ["config.json", "pytorch_model.bin", "preprocessor_config.json"]),
         ("yzd-v/DWPose", "dwpose", ["dw-ll_ucoco_384.pth"])]
for repo, sub, names in FILES:
    for n in names:
        hf_hub_download(repo, n, local_dir=os.path.join(M, sub))
        print("got", repo, n, flush=True)
fp = M + "/face-parse-bisent"; os.makedirs(fp, exist_ok=True)
subprocess.run([sys.executable, "-m", "gdown", "--id", "154JgKpzCPW82qINcVieuPH3fZ2e0P812", "-O", fp + "/79999_iter.pth"])
if not os.path.exists(fp + "/79999_iter.pth") or os.path.getsize(fp + "/79999_iter.pth") < 10_000_000:
    # Google Drive quota fallback: public copy of the same BiSeNet face-parsing weights
    shutil.copy(hf_hub_download("ManyOtherFunctions/face-parse-bisent", "79999_iter.pth"), fp + "/79999_iter.pth")
urllib.request.urlretrieve("https://download.pytorch.org/models/resnet18-5c106cde.pth", fp + "/resnet18-5c106cde.pth")
for f in ["musetalkV15/unet.pth", "dwpose/dw-ll_ucoco_384.pth", "sd-vae/diffusion_pytorch_model.bin",
          "whisper/pytorch_model.bin", "face-parse-bisent/79999_iter.pth", "face-parse-bisent/resnet18-5c106cde.pth"]:
    assert os.path.getsize(f"{M}/{f}") > 1_000_000, "missing " + f
print("all weights ready")

# face detector: its website often times out, so it ships with the dataset (name = sha256 prefix)
here = os.path.dirname(os.path.abspath(__file__))
hub = os.path.expanduser("~/.cache/torch/hub/checkpoints"); os.makedirs(hub, exist_ok=True)
shutil.copy(os.path.join(here, "s3fd.pth"), os.path.join(hub, "s3fd-619a316812.pth"))
print("face detector ready")
