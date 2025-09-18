import torch
from PIL import Image
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForImageClassification
from torchvision import transforms

# Check for CUDA availability
device = "cuda" if torch.cuda.is_available() else "cpu"

# 1. Artistic Style Identification (using a pre-trained model)
style_model_name = "nateraw/vit-base-patch16-224-in21k"  # Example: Fine-tuned ViT for style classification
style_model = AutoModelForImageClassification.from_pretrained(style_model_name).to(device)
style_tokenizer = AutoTokenizer.from_pretrained(style_model_name)

# 2. Image Captioning (using a pre-trained model)
caption_model_name = "Salesforce/blip-image-captioning-base" # Example: BLIP for image captioning
caption_tokenizer = AutoTokenizer.from_pretrained(caption_model_name)
caption_model = AutoModelForCausalLM.from_pretrained(caption_model_name).to(device)

# Image transformation for style classification
style_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Image transformation for captioning (BLIP specific - simpler)
caption_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize((0.48145466, 0.4578275, 0.40821073), (0.26862958, 0.26130269, 0.27587718))
])

def generate_caption_with_style(image_path):
    """
    Generates an image caption and identifies the artistic style.
    """
    try:
        image = Image.open(image_path).convert("RGB")
    except FileNotFoundError:
        return "Error: Image not found."
    except Exception as e:
        return f"Error: Could not open image. {e}"

    # 1. Identify Artistic Style
    style_image = style_transform(image).unsqueeze(0).to(device)
    with torch.no_grad():
        style_outputs = style_model(style_image)
        style_probabilities = torch.nn.functional.softmax(style_outputs.logits, dim=-1)
        predicted_style_idx = torch.argmax(style_probabilities, dim=-1).item()
        predicted_style = style_model.config.id2label[predicted_style_idx]

    # 2. Generate Image Caption
    caption_image = caption_transform(image).unsqueeze(0).to(device)
    with torch.no_grad():
        caption_output = caption_model.generate(inputs=caption_image, max_length=50)
        caption = caption_tokenizer.decode(caption_output[0], skip_special_tokens=True)

    return f"This image, in the style of {predicted_style}, depicts {caption}"

# Example usage with a synthetic image path (replace with a real image)
synthetic_image_path = "synthetic_image.jpg"

# Create a dummy image file for testing (optional, but good for a complete example)
dummy_image = Image.new("RGB", (224, 224), color="red")
dummy_image.save(synthetic_image_path)

final_caption = generate_caption_with_style(synthetic_image_path)
print(final_caption)