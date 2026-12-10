import os
import requests
import json
import numpy as np
import tensorflow as tf

def download_and_load_gpt2(model_size, model_dir):
#     # Validation model size
#     model_sizes = ("124M", "355M", "774M", "1558M")
#     base_url = "https://openaipublic.blob.core.windows.net/gpt-2/models"
    
#     filenames = ["checkpoint", "enoder.json", "hparams.json",
#     "model.ckpt.data-00000-of-00001", "model.ckpt.index",
#     "model.ckpt.meta", "vocab.bpe"]

#     os.makedirs(model_dir,exist_ok=True)

#     for filename in filenames:
#         file_url = os.path.join(base_url,model_size,filename)
#         file_path = os.path.join(model_dir,filename)
#         download_file(file_url,file_path)


    # load settings and params
    tf_ckpt_path = tf.train.latest_checkpoint(model_dir)
    settings = json.load(open(os.path.join(model_dir,"hparams.json")))
    params = load_gpt2_params_from_tf_ckpt(tf_ckpt_path,settings)
    return settings, params

# def download_file(url,destinaton):
#     try:
#         # Send a GET URL to download the file, disabling SSL verification
#         response = requests.get(url, stream = True, verify = False)

#         file_size = int(response)

def load_gpt2_params_from_tf_ckpt(ckpt_path,settings):
    # Initialize parameters dictionary with empty block for each layer
    params = {"blocks": [{} for _ in range(settings["n_layer"])]}

    # Iterate over each variables in the checkpoint
    for name, _ in tf.train.list_variables(ckpt_path):
        variable_array = tf.train.load_variable(ckpt_path, name)
        # Load the variable name to extract relevant parts 
        variable_name_parts = name.split("/")[1:] # Skip the 'model/' prefix

        # Identify the target dictionary for the variable
        target_dict = params
        if variable_name_parts[0].startswith("h"):
            layer_number = int(variable_name_parts[0][1:])
            target_dict = params["blocks"][layer_number]

        # Recursively acess or create nested dictionaries
        for key in variable_name_parts[1:-1]:
            target_dict = target_dict.setdefault(key,{})

        # Assign the variable array to the last key
        last_key = variable_name_parts[-1]
        target_dict[last_key] = variable_array
    return params

d_n_l = download_and_load_gpt2(model_size=355, model_dir='gpt2/355M')
print("Successfully loaded settings and parameters!")