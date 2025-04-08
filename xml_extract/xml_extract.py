### Extract a usable json config file from the Lutron DbXmlInfo.xml file

#   We load the file into a parsed-XML form and then walk the tree to extract the json
#   config. Output is a json file that has entries for each accessory:
#
# {
#     "host": <ip address>,
#     "apiPort": <ssh port>,
#     "username": <lutron-userid>,
#     "password": <lutron-password>,
#     "devices": [
#         {
#             "deviceType": "light/shade/fan",
#             "name": <accessory-name>,
#             "integrationID": <integration-id>,
#             "isDimmable": true,
#             "description": <area>/<area>/<name>
#         },
#         ...
#         ]
#     "platform": "Homeworks"
# }

#   Subtleties:
#       Areas can nest in the xml file. We need to do a recursive walk and remember the "parentage"

import json
import sys
import io

import xmltodict

device_count = 0
output_types = {}
json_file = None

def write_line(line):
    json_file.write(line+'\n')

def walk_areas(areas,match,prefix=''):
    global device_count, output_types
    if areas is None:
        return

    area_list = areas['Area']
    if isinstance(area_list,dict):
        area_list = [area_list]

    for area in area_list:
        text = f'{prefix}/{area["@Name"]}'
        # if we've found the area
        next_match = None if area['@Name'] == match else match

        #if next_match is None: print(text)

        outputs = area['Outputs']
        if outputs is not None:
            output_list = outputs['Output']
            if isinstance(output_list,dict):
                output_list = [output_list]
            for output in output_list:
                device_count += 1

                t = output['@OutputType']
                n = output['@Name']

                output_types[t] = output_types.get(t,0)+1

                # haven't found the match, skip display
                if next_match is not None:
                    continue

                is_dimmable = 'true'
                if t == 'NON_DIM_FLUORESCENT' or t == 'NON_DIM_INC':
                    is_dimmable = 'false'
                    print(f'{text+"/"+n} {output["@IntegrationID"]}')

                if json_file is not None:
                    write_line('{')
                    write_line(f' "deviceType": "{"shade" if t == "SYSTEM_SHADE" else "light"}",' )
                    write_line(f' "name": "{n}",')
                    write_line(f' "integrationID": "{output["@IntegrationID"]}",')
                    write_line(f' "isDimmable": {is_dimmable},')
                    write_line(f' "description": "{text+"/"+n}"')
                    write_line('},')

        walk_areas(area['Areas'], next_match, text )

def walk_dict(data, match):
    walk_areas(data['Project']['Areas'], match)
    print(device_count, output_types)

# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    with io.open(sys.argv[1], 'r') as xml_file:
        data = xmltodict.parse(xml_file.read())
        pass

    match = None
    i = 2
    while i < len(sys.argv):
        if i < len(sys.argv) + 1 and sys.argv[i] == '-o':
            json_file = io.open(sys.argv[i+1], 'w')
        elif i < len(sys.argv) + 1 and sys.argv[i] == '-m':
            match = sys.argv[i+1]
        else:
            print(f'{sys.argv[i]} is not a valid argument')
            sys.exit(1)
        i += 2

    walk_dict(data, match)
# See PyCharm help at https://www.jetbrains.com/help/pycharm/
