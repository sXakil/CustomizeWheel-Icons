#!/bin/bash

import json
import shutil
import os
import zipfile


# Load 
with open('./thiings.json') as f:
  data = json.load(f)
  thiings = data['items']

with open("./openmoji.json") as f:
  openmoji = json.load(f)

def sanitize_tags(tags):
  for t in tags:
    for c in tags:
      if t == c:
        continue
      if t in c or t[:-1] in c:
        tags.remove(t)
        break

# Clean Ups
id = 1
for thiing in thiings:
  del thiing['file_name']
  del thiing['added_on']
  del thiing['volume']
  sanitize_tags(thiing['tags'])
  thiing['id'] = id
  id += 1

id = 1
for emoji in openmoji:
  emoji['slug'] = emoji['hexcode']
  del emoji['hexcode']
  del emoji['emoji']
  del emoji['subgroups']
  emoji['title'] = emoji['annotation'].title()
  del emoji['annotation']
  del emoji['openmoji_tags']
  del emoji['openmoji_author']
  del emoji['openmoji_date']
  del emoji['skintone']
  del emoji['skintone_combination']
  del emoji['skintone_base_emoji']
  del emoji['skintone_base_hexcode']
  del emoji['unicode']
  del emoji['order']
  group = emoji['group']
  group = group.replace("extras-", "")
  group = group.replace("-", " & ")
  emoji['category'] = group.title()
  del emoji['group']
  emoji['tags'] = emoji['tags'].split(', ')
  sanitize_tags(emoji['tags'])
  emoji['id'] = id
  id += 1

#Validate 
def has_thiing(item):
  return os.path.isfile(f'./thiings/{item["slug"]}.png')

thiings[:] = [thiing for thiing in thiings if has_thiing(thiing)]

def has_openmoji(item):
  return os.path.isfile(f'./openmoji/{item["slug"]}.png')

openmoji[:] = [emoji for emoji in openmoji if has_openmoji(emoji)]


# Index Categories
thiings_categories = {}
for thiing in thiings:
  category = thiing['category']
  if category not in thiings_categories:
    thiings_categories[category] = []
  thiings_categories[category].append(thiing['id'])

openmoji_categories = {}
for emoji in openmoji:
  category = emoji['category']
  if category not in openmoji_categories:
    openmoji_categories[category] = []
  openmoji_categories[category].append(emoji['id'])

# Save
thiings = [dict(sorted(d.items())) for d in thiings]
with open('./outputs/thiings.json', 'w') as f:
  json.dump(thiings, f)
  print(f"Processed and validated {len(thiings)} thiings")

with open('./outputs/thiings_categories.json', 'w') as f:
  json.dump(thiings_categories, f)
  print(f"Indexed {len(thiings_categories)} thiings categories")

openmoji = [dict(sorted(d.items())) for d in openmoji]
with open('./outputs/openmoji.json', 'w') as f:
  json.dump(openmoji, f)
  print(f"Processed and validated {len(openmoji)} openmoji")

with open('./outputs/openmoji_categories.json', 'w') as f:
  json.dump(openmoji_categories, f)
  print(f"Indexed {len(openmoji_categories)} openmoji categories")

 

with zipfile.ZipFile('icons.zip', 'w') as zf:
  for root, dirs, files in os.walk('./outputs'):
    for file in files:
      filepath = os.path.join(root, file)
      arcname = os.path.relpath(filepath, './outputs')
      zf.write(filepath, arcname)
      
  for folder in ['./thiings', './openmoji']:
    for root, dirs, files in os.walk(folder):
      for file in files:
        filepath = os.path.join(root, file)
        arcname = os.path.relpath(filepath, '.')
        zf.write(filepath, arcname)