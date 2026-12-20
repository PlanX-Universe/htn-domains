"""
Satellite PDDL -> HPDL Converter
==================================
Converts Satellite raw_prob files (Q-Maker format) to HPDL problem instances
compatible with the satellite.hpdl domain.

Key transformations:
  1. Drop (not_calibrated ...) init facts — not a predicate in the HPDL domain;
     instruments start uncalibrated by absence of (calibrated ?i).
  2. Convert (:goal (and (have_image dir mode) ...)) to
     (:goal-tasks (sequence (do_mission dir mode) ...))
  3. Set requirements to :typing only.
  4. Keep all other init facts unchanged: pointing, power_avail, on_board,
     supports, calibration_target.

Usage:
  python3 convert_satellite.py --input_dir <raw_probs_dir> --output_dir <output_dir>

  Processes all *.raw_prob files in input_dir and writes *.hpdl files to output_dir.
"""

import os
import re
import argparse


def extract_section(content, section_name):
    """Extract content of a section using stack-based parenthesis matching."""
    start_pattern = rf'\(\s*:{section_name}\s*'
    start_match = re.search(start_pattern, content)
    if not start_match:
        raise ValueError(f"No :{section_name} section found")
    start_index = start_match.end()
    stack = 1
    extracted = []
    for char in content[start_index:]:
        if char == '(':
            stack += 1
        elif char == ')':
            stack -= 1
        extracted.append(char)
        if stack == 0:
            break
    return ''.join(extracted[:-1]).strip()


def convert(input_file, output_dir):
    with open(input_file, 'r') as f:
        content = f.read()

    problem_name = "problem_" + os.path.splitext(os.path.basename(input_file))[0]

    # --- Objects ---
    objects_content = extract_section(content, 'objects')

    # --- Init ---
    init_content = extract_section(content, 'init')
    init_lines = []
    for line in init_content.split('\n'):
        line = line.strip()
        if not line:
            continue
        # Normalise spacing
        line = re.sub(r'\(\s+', '(', line)
        line = re.sub(r'\s+\)', ')', line)
        line = re.sub(r'\s+', ' ', line)
        # Drop not_calibrated — instruments start uncalibrated by default in HPDL domain
        if re.match(r'\(not_calibrated\b', line):
            continue
        init_lines.append(line)

    # --- Goal -> goal-tasks ---
    goal_content = extract_section(content, 'goal')
    goal_tasks = []
    for match in re.finditer(r'\(\s*have_image\s+([\w-]+)\s+([\w-]+)\s*\)', goal_content):
        direction = match.group(1)
        mode = match.group(2)
        goal_tasks.append(f"(do_mission {direction} {mode})")

    # --- Build HPDL ---
    lines = []
    lines.append(f"(define (problem {problem_name})")
    lines.append(" (:domain satellite)")
    lines.append(" (:requirements :typing)")
    lines.append(" (:objects")
    for line in objects_content.split('\n'):
        stripped = line.strip()
        if stripped:
            lines.append(f"     {stripped}")
    lines.append(" )")
    lines.append(" (:init")
    for line in init_lines:
        lines.append(f"     {line}")
    lines.append(" )")
    lines.append(" (:goal-tasks (sequence")
    for task in goal_tasks:
        lines.append(f"     {task}")
    lines.append("     )")
    lines.append(" )")
    lines.append(")")

    # --- Write output ---
    os.makedirs(output_dir, exist_ok=True)
    out_name = os.path.splitext(os.path.basename(input_file))[0] + ".hpdl"
    out_path = os.path.join(output_dir, out_name)
    with open(out_path, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Convert Satellite raw_prob files to HPDL.")
    parser.add_argument("--input_dir",  required=True, help="Directory containing *.raw_prob files")
    parser.add_argument("--output_dir", required=True, help="Directory to write *.hpdl files")
    args = parser.parse_args()

    files = sorted(f for f in os.listdir(args.input_dir) if f.endswith(".raw_prob"))
    if not files:
        print(f"No .raw_prob files found in {args.input_dir}")
        return

    for filename in files:
        input_file = os.path.join(args.input_dir, filename)
        out_path = convert(input_file, args.output_dir)
        print(f"  {filename} -> {out_path}")

    print(f"\nConverted {len(files)} files.")


if __name__ == "__main__":
    main()
