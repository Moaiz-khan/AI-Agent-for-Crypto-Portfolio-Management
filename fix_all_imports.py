import os
#this file is created to change erl to frl in order to conect all the files 
# The folder we want to fix
target_folder = r"ml/finrl"

# The shorthand files to look for
# Added data_config to the list
# Final comprehensive list of shorthand files
files_to_fix = [
    "erl_config", "erl_replay_buffer", "erl_evaluator", 
    "erl_agent", "erl_net", "erl_run", "trade_simulator", 
    "data_config", "metrics", "evaluate_performance"
]
def fix_imports_in_folder(folder):
    for filename in os.listdir(folder):
        if filename.endswith(".py"):
            file_path = os.path.join(folder, filename)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            new_content = content
            for module in files_to_fix:
                # Replaces 'from module import' with 'from ml.finrl.module import'
                old_import = f"from {module} import"
                new_import = f"from ml.finrl.{module} import"
                new_content = new_content.replace(old_import, new_import)
            
            if new_content != content:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)
                print(f"✅ Fixed imports in: {filename}")

if __name__ == "__main__":
    if os.path.exists(target_folder):
        fix_imports_in_folder(target_folder)
        print("\n🚀 All imports standardized to 'ml.finrl.*'!")
    else:
        print("❌ Error: ml/finrl folder not found. Run this from the project root.")