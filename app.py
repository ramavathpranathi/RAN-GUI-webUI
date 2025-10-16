import os
import sys
from flask import Flask, request, render_template, jsonify
from flask_cors import CORS

# Import the config handler
try:
    from config_handler import update_config_param
except ImportError as e:
    print(f"ERROR: Could not import config_handler: {e}")
    sys.exit(1)

app = Flask(__name__)
CORS(app)

# Configuration file path
CONFIG_FILE = "/home/artgaragepc4/Downloads/ran gui/backend/openairinterface5g-develop/targets/PROJECTS/GENERIC-NR-5GC/CONF/gnb1.prs.band78.fr1.106PRB.usrpx310_backend.conf"

print(f"🚀 Flask backend starting...")
print(f"📁 Config file: {CONFIG_FILE}")
print(f"📂 File exists: {os.path.isfile(CONFIG_FILE)}")

# Check file permissions
try:
    if os.path.isfile(CONFIG_FILE):
        print(f"✅ File permissions: {oct(os.stat(CONFIG_FILE).st_mode)[-3:]}")
        print(f"📊 File size: {os.path.getsize(CONFIG_FILE)} bytes")
        print(f"📖 Can read: {os.access(CONFIG_FILE, os.R_OK)}")
        print(f"✏️ Can write: {os.access(CONFIG_FILE, os.W_OK)}")
    else:
        print("❌ Config file not found!")
except Exception as e:
    print(f"❌ Error checking file: {e}")

# ✅ CORRECTED parameter mapping
PARAM_MAP = {
    'Frequency': 'absoluteFrequencySSB',              
    'Power': 'ssPBCH_BlockPower',                     
    'SST': 'sst',                                     
    'CellID': 'physCellId',                          
    'GNB_Address': 'GNB_IPV4_ADDRESS_FOR_NG_AMF',    
    'AMF_Address': 'amf_ip_address',                  
    'SDR_Address': 'sdr_addrs',                       
    'SD': 'sd',                                       
    'MCC': 'mcc',                                     
    'TAC': 'tracking_area_code',                      
    'MNC': 'mnc',                                     
    'SRS': 'do_SRS'                                   
}

@app.route('/')
def home():
    """Serve the main HTML page"""
    try:
        return render_template('index.html')
    except Exception as e:
        return f"Error loading page: {e}", 500
""" """ a """ """
@app.route('/update-config', methods=['POST'])
def update_config():
    """Handle configuration updates from the web UI"""
    print("\n" + "="*60)
    print("🔧 RECEIVED CONFIG UPDATE REQUEST")
    print("="*60)
    
    try:
        data = request.form
        print(f"📝 Form data received: {dict(data)}")
        
        if not data:
            return jsonify({"status": "error", "message": "No data received"}), 400
        
        # Verify file exists and is writable before processing
        if not os.path.isfile(CONFIG_FILE):
            return jsonify({"status": "error", "message": f"Config file not found: {CONFIG_FILE}"}), 500
            
        if not os.access(CONFIG_FILE, os.W_OK):
            return jsonify({"status": "error", "message": "Config file is not writable"}), 500
        
        # Read current file content for comparison
        try:
            with open(CONFIG_FILE, 'r') as f:
                original_content = f.read()
            print(f"📖 Original file size: {len(original_content)} characters")
        except Exception as e:
            print(f"❌ Error reading original file: {e}")
            original_content = ""
        
        updated_params = {}
        successful_updates = 0
        
        for form_name, config_name in PARAM_MAP.items():
            if form_name in data and data[form_name]:
                new_value = data[form_name].strip()
                if not new_value:  # Skip empty values
                    continue
                    
                print(f"\n🔧 Processing: {form_name} -> {config_name} = {new_value}")
                
                # Handle special formatting for certain parameters
                try:
                    if form_name == 'AMF_Address':
                        formatted_value = new_value
                    elif form_name == 'GNB_Address': 
                        formatted_value = new_value
                    elif form_name == 'SDR_Address':
                        formatted_value = new_value
                    elif form_name == 'MCC':
                        formatted_value = str(new_value).zfill(3)
                    elif form_name == 'MNC':
                        formatted_value = str(new_value).zfill(2)
                    elif form_name == 'SD':
                        if not new_value.startswith('0x'):
                            try:
                                decimal_val = int(new_value)
                                formatted_value = f"0x{decimal_val:06x}"
                            except ValueError:
                                if all(c in '0123456789abcdefABCDEF' for c in new_value):
                                    formatted_value = f"0x{new_value}"
                                else:
                                    formatted_value = new_value
                        else:
                            formatted_value = new_value
                    elif form_name in ['Frequency', 'Power', 'CellID', 'TAC', 'SRS', 'SST']:
                        try:
                            if '.' in new_value:
                                float(new_value)
                            else:
                                int(new_value)
                            formatted_value = new_value
                        except ValueError:
                            print(f"⚠️ WARNING: {form_name} should be numeric, got: {new_value}")
                            formatted_value = new_value
                    else:
                        formatted_value = new_value
                        
                    print(f"📝 Formatted value: {formatted_value}")
                    
                    # Update the configuration
                    updated = update_config_param(CONFIG_FILE, config_name, formatted_value)
                    
                    if updated:
                        successful_updates += 1
                        updated_params[config_name] = "✅ UPDATED"
                    else:
                        updated_params[config_name] = "❌ NOT FOUND"
                    
                    result_symbol = "✅" if updated else "❌"
                    print(f"{result_symbol} Update result for {form_name} ({config_name}): {'SUCCESS' if updated else 'FAILED'}")
                    
                except Exception as param_error:
                    print(f"❌ Error updating {form_name} ({config_name}): {param_error}")
                    updated_params[config_name] = f"❌ ERROR: {str(param_error)}"
        
        # Check if file content actually changed
        try:
            with open(CONFIG_FILE, 'r') as f:
                new_content = f.read()
            content_changed = new_content != original_content
            print(f"📊 File content changed: {content_changed}")
            print(f"📊 New file size: {len(new_content)} characters")
        except Exception as e:
            print(f"❌ Error reading updated file: {e}")
            content_changed = False
        
        if not updated_params:
            return jsonify({"status": "error", "message": "No valid parameters received"}), 400
            
        print(f"\n📊 Final results: {updated_params}")
        print(f"🎯 Successful updates: {successful_updates}")
        print(f"📁 File content changed: {content_changed}")
        print("="*60)
        
        return jsonify({
            "status": "success", 
            "updated": updated_params,
            "successful_updates": successful_updates,
            "file_changed": content_changed
        })
        
    except Exception as e:
        print(f"❌ Fatal error in update_config: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "message": f"Server error: {str(e)}"}), 500

@app.route('/view-config')
def view_config():
    """View current config file content - for debugging"""
    try:
        with open(CONFIG_FILE, 'r') as f:
            content = f.read()
        return f"<pre>{content}</pre>"
    except Exception as e:
        return f"Error reading config: {e}"

if __name__ == '__main__':
    print("\n🚀 Starting Flask server with ENHANCED DEBUGGING...")
    print(f"📁 Config file: {CONFIG_FILE}")
    print(f"🔧 Parameter mappings loaded: {len(PARAM_MAP)} parameters")
    print("🌐 Server will be available at: http://127.0.0.1:5000")
    print("🔍 View config at: http://127.0.0.1:5000/view-config")
    print("-" * 60)
    app.run(debug=True, host='127.0.0.1', port=5000)
