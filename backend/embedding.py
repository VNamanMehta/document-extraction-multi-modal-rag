from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import torch

# Initialize the CLIP Model for unified embeddings
clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32") # Converts text to chunks, chunks to embeddings, converts images to embeddings
clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32") # The clip processor makes sure the format of the input to the clip model is according to the acceptable standards.

def embed_image(image_data): #image data can be a path or an image itself.
    """Embed an image using the CLIP model."""
    if isinstance(image_data, str): # If path
        image = Image.open(image_data).convert("RGB")
    else: # If PIL image (base64)
        image = image_data.convert("RGB")

    inputs = clip_processor(images=image, return_tensors="pt") #returns the tensors as pytorch tensors
    with torch.no_grad():
        input_features = clip_model.get_image_features(**inputs) # Get the image features
        # Normalize the feature embeddings to unit vectors
        '''
        It normalizes the feature vectors to a unit length because it makes the comparison between different vectors more reliable.
    dim=-1
    The dim parameter specifies the dimension along which the normalization should be performed.
    -1 refers to the last dimension of a tensor. The input_features tensor has a shape like [batch_size, embedding_size], 
    using dim=-1 ensures that each individual feature vector is normalized independently.
    E.G.,if the input_features.shape is [10, 512], meaning 10 images with 512-dimensional feature vectors each, 
    dim=-1 will apply the norm() operation to each of the 10 vectors separately along the 512-dimensional axis.
    keepdim=True
    This parameter controls the output shape of the tensor after the norm() operation. 
    When keepdim=True, the dimension that was reduced by the operation is kept, but its size is set to 1. 
    This is crucial for broadcasting during the division step.
    Without keepdim=True: The norm() operation on a [10, 512] tensor with dim=-1 would return a [10] tensor. 
    When you try to divide the [10, 512] input_features by the [10] tensor, you would get a broadcasting error.
    With keepdim=True: The norm() operation returns a [10, 1] tensor. 
    PyTorch can then automatically broadcast this [10, 1] tensor to match the shape of the [10, 512] input_features tensor.
    This means each 512-dimensional vector is divided by its corresponding single norm value.
'''
        input_features = input_features/ input_features.norm(dim=-1, keepdim=True)
        return input_features.squeeze().numpy() # Convert the PyTorch tensor to a numpy array and remove any singleton dimensions
    
def embed_text(text):
    """Embed text using the CLIP model."""
    inputs = clip_processor(
        text=text,
        return_tensors="pt", 
        padding=True, 
        truncation=True, 
        max_length=77 # CLIP's max token length
        )
    with torch.no_grad(): # ensures that no gradients are tracked for the clip models parameters,
        # as we only want to get the features and not train it further
        input_features = clip_model.get_text_features(**inputs)
        # Normalize the feature embeddings to unit vectors
        input_features = input_features / input_features.norm(dim=-1, keepdim=True)
        return input_features.squeeze().numpy()