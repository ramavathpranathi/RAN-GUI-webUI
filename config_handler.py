import re
import os

def update_config_param(file_path, param_name, new_value):
    """
    Update configuration parameters in the 5G gNB config file.
    Handles complex nested parameters and various data formats.
    """
    print(f"🔍 Trying to open file: {file_path}")
    print(f"📂 File exists: {os.path.isfile(file_path)}")
    print(f"🎯 Updating {param_name} to {new_value}")
    
    if not os.path.isfile(file_path):
        print(f"❌ ERROR: File does not exist! Path tried: {file_path}")
        raise FileNotFoundError(f"Config file not found at: {file_path}")
    
    try:
        with open(file_path, 'r') as file:
            lines = file.readlines()
    except Exception as e:
        print(f"❌ ERROR: Could not read file: {e}")
        return False
    
    updated = False
    new_lines = []
    
    for line in lines:
        # Skip commented lines
        if line.lstrip().startswith("#"):
            new_lines.append(line)
            continue
            
        original_line = line
        
        try:
            # Handle different parameter types with specific patterns based on your config file
            if param_name == "amf_ip_address":
                # Pattern: amf_ip_address = ({ ipv4 = "127.0.0.1"; });
                pattern = r'(amf_ip_address\s*=\s*\(\{\s*ipv4\s*=\s*")([^"]*)(".*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<3>', line)
                    updated = True
                    print(f"✅ Updated amf_ip_address: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "GNB_IPV4_ADDRESS_FOR_NG_AMF":
                # Pattern: GNB_IPV4_ADDRESS_FOR_NG_AMF = "127.0.0.1";
                pattern = r'(GNB_IPV4_ADDRESS_FOR_NG_AMF\s*=\s*")([^"]*)(".*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<3>', line)
                    updated = True
                    print(f"✅ Updated GNB_IPV4_ADDRESS_FOR_NG_AMF: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "sdr_addrs":
                # Pattern: sdr_addrs = "long_string_value"
                pattern = r'(sdr_addrs\s*=\s*")([^"]*)(".*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<3>', line)
                    updated = True
                    print(f"✅ Updated sdr_addrs: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "absoluteFrequencySSB":
                # Pattern: absoluteFrequencySSB                                           = 621312;
                pattern = r'(absoluteFrequencySSB\s*=\s*)\d+(.*)'
                if re.search(pattern, line):
                    # Preserve the exact spacing format
                    parts = line.split('=')
                    if len(parts) >= 2:
                        # Keep the original spacing before = and after ;
                        before_equals = parts[0]
                        after_equals = parts[1]
                        # Extract the semicolon and any trailing content
                        if ';' in after_equals:
                            semicolon_part = after_equals[after_equals.find(';'):]
                            line = f"{before_equals}= {new_value}{semicolon_part}"
                        else:
                            line = f"{before_equals}= {new_value};"
                    updated = True
                    print(f"✅ Updated absoluteFrequencySSB: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "ssPBCH_BlockPower":
                # Pattern: ssPBCH_BlockPower = -25;
                pattern = r'(ssPBCH_BlockPower\s*=\s*)-?\d+(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<2>', line)
                    updated = True
                    print(f"✅ Updated ssPBCH_BlockPower: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "physCellId":
                # Pattern: physCellId = 0;
                pattern = r'(physCellId\s*=\s*)\d+(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<2>', line)
                    updated = True
                    print(f"✅ Updated physCellId: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "nr_cellid":
                # Pattern: nr_cellid = 12345678L
                pattern = r'(nr_cellid\s*=\s*)([0-9]+)L?(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}L\g<3>', line)
                    updated = True
                    print(f"✅ Updated nr_cellid: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "do_SRS":
                # Pattern: do_SRS = 0;
                pattern = r'(do_SRS\s*=\s*)\d+(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<2>', line)
                    updated = True
                    print(f"✅ Updated do_SRS: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "tracking_area_code":
                # Pattern: tracking_area_code = 3;
                pattern = r'(tracking_area_code\s*=\s*)\d+(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<2>', line)
                    updated = True
                    print(f"✅ Updated tracking_area_code: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "mcc" and "plmn_list" in line:
                # Pattern: plmn_list = ({ mcc = 001; mnc = 01; ...
                pattern = r'(plmn_list\s*=\s*\(\{\s*mcc\s*=\s*)(\d+)(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<3>', line)
                    updated = True
                    print(f"✅ Updated mcc in plmn_list: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "mnc" and "plmn_list" in line:
                # Pattern: ... mnc = 01; ...
                pattern = r'(.*mnc\s*=\s*)(\d+)(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<3>', line)
                    updated = True
                    print(f"✅ Updated mnc in plmn_list: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "sst" and "plmn_list" in line:
                # Pattern: ... sst = 3; ... (first occurrence)
                pattern = r'(.*snssaiList\s*=\s*\(\{\s*sst\s*=\s*)(\d+)(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<3>', line)
                    updated = True
                    print(f"✅ Updated sst in plmn_list: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
            elif param_name == "sd" and "plmn_list" in line:
                # Pattern: ... sd = 0x030609; ... (first occurrence)
                pattern = r'(.*sd\s*=\s*)(0x[0-9a-fA-F]+)(.*)'
                if re.search(pattern, line):
                    line = re.sub(pattern, rf'\g<1>{new_value}\g<3>', line)
                    updated = True
                    print(f"✅ Updated sd in plmn_list: {original_line.strip()}")
                    print(f"   New value: {line.strip()}")
                    
        except Exception as regex_error:
            print(f"⚠️ WARNING: Regex error for {param_name}: {regex_error}")
            # Continue with original line if regex fails
            pass
            
        new_lines.append(line)
    
    # Write the updated content back to file
    if updated:
        try:
            # Create backup first
            backup_path = file_path + '.backup'
            with open(backup_path, 'w') as backup_file:
                with open(file_path, 'r') as original_file:
                    backup_file.write(original_file.read())
            print(f"📋 Backup created at: {backup_path}")
            
            # Write the updated content
            with open(file_path, 'w') as file:
                file.writelines(new_lines)
            print(f"✅ Successfully updated {param_name} in file.")
            
            # Verify the file was written
            if os.path.getsize(file_path) > 0:
                print(f"📁 File size after update: {os.path.getsize(file_path)} bytes")
            else:
                print("⚠️ WARNING: File appears to be empty after update!")
                
        except Exception as write_error:
            print(f"❌ ERROR: Could not write to file: {write_error}")
            return False
    else:
        print(f"⚠️ WARNING: Parameter {param_name} not found in config!")
        
    return updated


def read_config_values(file_path):
    """
    Read current values from the config file and return a dict keyed by config param names.
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Config file not found at: {file_path}")

    with open(file_path, 'r') as f:
        content = f.read()

    def search(pattern, default=None, flags=0):
        m = re.search(pattern, content, flags)
        return m.group(1).strip() if m else default

    values = {}
    # Simple direct values
    values['absoluteFrequencySSB'] = search(r'absoluteFrequencySSB\s*=\s*(\d+)')
    values['ssPBCH_BlockPower'] = search(r'ssPBCH_BlockPower\s*=\s*(-?\d+)')
    values['physCellId'] = search(r'physCellId\s*=\s*(\d+)')
    values['nr_cellid'] = search(r'nr_cellid\s*=\s*([0-9]+)L?')
    values['do_SRS'] = search(r'do_SRS\s*=\s*(\d+)')
    values['tracking_area_code'] = search(r'tracking_area_code\s*=\s*(\d+)')
    values['GNB_IPV4_ADDRESS_FOR_NG_AMF'] = search(r'GNB_IPV4_ADDRESS_FOR_NG_AMF\s*=\s*"([^"]+)"')
    values['amf_ip_address'] = search(r'amf_ip_address\s*=\s*\(\{\s*ipv4\s*=\s*"([^"]+)"')
    values['sdr_addrs'] = search(r'sdr_addrs\s*=\s*"([^"]+)"')

    # plmn_list composite
    values['mcc'] = search(r'plmn_list\s*=\s*\(\{\s*mcc\s*=\s*(\d+)')
    values['mnc'] = search(r'plmn_list.*?mnc\s*=\s*(\d+)', flags=re.S)
    values['sst'] = search(r'snssaiList\s*=\s*\(\{\s*sst\s*=\s*(\d+)', flags=re.S)
    values['sd'] = search(r'snssaiList.*?sd\s*=\s*(0x[0-9a-fA-F]+)', flags=re.S)

    # Clean None values
    return {k: v for k, v in values.items() if v is not None}
