from pyprc import *

import os
import sys
import platform

IS_WINDOWS = platform.system() == "Windows"

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def is_hex(value):
    #There is no built in way to differentiate a regular int from a hex int
    #Assume anything higher than 0x00FFFFFFFF is hex since Smash Ultimate known hashes don't go any lower than that
    if type(value) is int:
        return value >= 0x10**8
    return False

def hash_var(in_var):
    #Hash all string and hex variables within a container, excluding encoded strings
    if type(in_var) in [list, tuple]:
        new_list = [hash_var(item) for item in in_var]
        return tuple(new_list) if type(in_var) is tuple else new_list
    if type(in_var) is dict:
        return {hash_var(key): hash_var(val) for key, val in in_var.items()}
    if type(in_var) is str or is_hex(in_var):
        return hash(in_var)
    return in_var

def param_var(value):
    #Convert a variable or container to a param-like object
    if type(value) is str or is_hex(value):
        return param.hash(hash(value))
    if type(value) is bytes:
        return param.str(value.decode())
    if type(value) is bool:
        return param.bool(value)
    if type(value) is int:
        return param.i32(value)
    if type(value) is float:
        return param.float(value)
    if type(value) in [list, tuple]:
        return param.list([param_var(item) for item in value])
    if type(value) is dict:
        return param.struct([(hash(key), param_var(val)) for key, val in value.items()])

def get_param_entry_from_name(param_list, struct_key, in_name):
    #Return the first list entry where the name matches the value of the key
    return next(entry for index, entry in enumerate(param_list) if entry[struct_key].value == hash(in_name))

def get_struct_value(in_struct, in_key):
    try:
        return in_struct[in_key].value
    except TypeError:
        return in_struct[in_key]
    except IndexError:
        return None

def set_struct_value(in_struct, in_key, value):
    try:
        in_struct[in_key].value = value
    except IndexError:
        pass

def merge_structs(source_struct, target_struct):
    #Assign matching field values of the target to the source
    for hash, item in target_struct:
        try:
            source_struct[hash].value = item.value
        except (IndexError, TypeError):
            continue

def param_list_append(param_list, value):
    new_list = list(param_list)
    new_list.append(value)
    param_list.set_list(new_list)

def param_list_extend(param_list, value):
    new_list = list(param_list)
    new_list.extend(value)
    param_list.set_list(new_list)

def param_struct_add(param_struct, key, value):
    new_list = list(param_struct)
    new_list.append((key, value))
    param_struct.set_struct(new_list)