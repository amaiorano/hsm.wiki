# Author: Antonio Maiorano (amaiorano@gmail.com)
# Script to generate the _Sidebar.md files for each chapter of the HSM book,
# as well as the root _Sidebar.md and the Table-of-Contents.md.
# Run from root of hsm.wiki folder: python tools/generate-sidebars.py

import os
import sys
import re
import tempfile
import distutils.dir_util as dir_util
import distutils.file_util as file_util
from subprocess import *
from os import path

MD_TO_TOC_CMD = "python ../md-to-toc/md-to-toc.py"

MD_FILES = [
	"ch1/Chapter-1.-Getting-Started.md",
	"ch2/Chapter-2.-The-Basics.md",
	"ch3/Chapter-3.-The-H-in-HSM.md",
	"ch4/Chapter-4.-Advanced-Techniques.md",
	"ch5/Chapter-5.-Best-Practices.md",
]
	
SIDEBAR_ROOT_HEADER = """\
#### Wiki ####
- [Home](Home)

#### Book ####
- [Table of Contents](Table-of-Contents)
- [Chapter 1. Getting Started](Chapter-1.-Getting-Started)
- [Chapter 2. The Basics](Chapter-2.-The-Basics)
- [Chapter 3. The H in HSM](Chapter-3.-The-H-in-HSM)
- [Chapter 4. Advanced Techniques](Chapter-4.-Advanced-Techniques)
- [Chapter 5. Best Practices](Chapter-5.-Best-Practices)
"""

SIDEBAR_TOC_HEADER = """\

#### Sections ####
"""

def generate_root_toc():
	toc_filespec = "./Table-of-Contents.md"
	file = open(toc_filespec, 'w')
	for source_md_filespec in MD_FILES:
		basename_noext = os.path.splitext(os.path.basename(source_md_filespec))[0]
		friendly_name = basename_noext.replace('-', ' ')
		file.write('## [{0}]({0}) ##\n'.format(friendly_name))
		output = Popen(MD_TO_TOC_CMD + " " + source_md_filespec, shell=True, stdout=PIPE, universal_newlines=True).communicate()[0]
		output = output.replace('(#', '({}#'.format(basename_noext))
		file.write(output)
		file.write('\n')
	file.close()
	print("Generated: {}".format(toc_filespec))

def generate_root_sidebar():
	sidebar_filespec = "./_Sidebar.md"
	file = open(sidebar_filespec, 'w')
	file.write(SIDEBAR_ROOT_HEADER)
	file.close()
	print("Generated root sidebar: {}".format(sidebar_filespec))
	
def generate_sidebar(source_md_filespec):
	sidebar_filespec = os.path.dirname(source_md_filespec) + "/_Sidebar.md";
	output = Popen(MD_TO_TOC_CMD + " " + source_md_filespec, shell=True, stdout=PIPE, universal_newlines=True).communicate()[0]
	file = open(sidebar_filespec, 'w')
	file.write(SIDEBAR_ROOT_HEADER)
	file.write(SIDEBAR_TOC_HEADER)
	file.write(output)
	file.close()
	print("Generated: {} from {}".format(sidebar_filespec, source_md_filespec))

def md_filespec_to_title(md_filespec):
	'''Converts "ch1/Chapter-1.-Getting-Started.md" to "Chapter-1. Getting Started"'''
	result = md_filespec.replace('-', ' ').replace('.md', '')
	m = re.compile(".*/(.*)").match(result)
	if m != None:
		result = m.group(1)
	return result

def to_github_anchor(title):
	# Convert to lower case and replace spaces with dashes
	anchor_name = title.strip().lower().replace(' ', '-')
	# Strip all invalid characters
	anchor_name = re.sub("[^A-Za-z0-9\-_]", "", anchor_name)
	return '#' + anchor_name

MARKDOWN_IMAGE_RE = re.compile(r"!\[.*?\]\(.*?\)")	
MARKDOWN_LINK_RE = re.compile(r"(?P<text>.*?\[.*?\])\((?P<page>.*?)(?P<anchor>#.*?|)\)(?P<rest>.*)")
	
def convert_to_single_page_link(s):
	# Check if s contains a link at all (usually it doesn't)
	if s.find("](") == -1:
		return s
		
	if s.count("](") > 1:
		print("!!! WARNING !!! More than one link on this line, may not be processed correctly: " + s.strip('\n'))

	# Leave external links alone
	if s.find(r"](http") != -1:
		return s

	# Discard Prev/Next chapter lines at the end of each chapter as it doesn't make sense in a single page view
	if s.find('[Prev (') != -1 or s.find('[Next (') != -1:
		return ""
		
	# Leave image links alone
	if MARKDOWN_IMAGE_RE.search(s) != None:
		return s

	# If it's a regular link, modify the s so that it can link to an anchor on the same page
	m = MARKDOWN_LINK_RE.match(s)
	if m != None:
		if len(m.group('anchor')): # if there's an anchor, remove the 'page' part
			s = "{}({}){}\n".format(m.group('text'), m.group('anchor'), m.group('rest'))
		else: # no anchor, only page, let's convert it to an anchor
			page_anchor = to_github_anchor(m.group('page')) + '-1' # append '-1' to link to actual title, not the one in the TOC
			s = "{}({}){}\n".format(m.group('text'), page_anchor, m.group('rest'))
	return s
	
def generate_single_page_book():
	'''Generates a single page md file for the entire book. Run this last, after sidebars, etc. have been updated'''
	filespec = "./Single-Page-Version.md"
	out_file = open(filespec, 'w')
	out_file.write('# HSM Book (Single Page) #\n\n')
	
	input_files = ['Table-of-Contents.md']
	input_files += MD_FILES
	
	for f in input_files:
		in_file = open(f, 'r')		
		title = md_filespec_to_title(f)
		out_file.write('# {} #\n\n'.format(title))
		for line in in_file.readlines():
			line = convert_to_single_page_link(line)
			out_file.write(line)		
		out_file.write("\n\n")

	print("Generated single page book: {}".format(filespec))

def generate_and_copy_single_page_html_book():
	'''Converts Single-Page-Version.md to HSM_Book.html and copies it and images to hsm directory'''
	print("Converting single page book to html book")
	output_base_dir = "../hsm/"
	output_dir = path.join(output_base_dir, "doc/")
	temp_html_path = path.join(tempfile.gettempdir(), "HSM_Book.html")
	final_html_path = path.join(output_dir, "HSM_Book.html")
	final_images_path = path.join(output_dir, "images/")

	try:
		import grip
	except:
		print("You must install grip to convert to html (run 'pip install grip'")
		return -1

	try:
		grip.command.main("Single-Page-Version.md --export {}".format(temp_html_path))
	except Exception as e:
		print("grip failed: {}".format(e))
		return -1

	if not path.exists(output_base_dir):
		print("Output directory '{}' not found, cannot update single page html book".format(output_base_dir))
		return -1
	if not path.exists(output_dir):
		os.mkdir(output_dir)
	a = file_util.copy_file(temp_html_path, final_html_path, update=1)
	files_updated = []
	files_updated += [file_util.copy_file(temp_html_path, final_html_path, update=1)[0]]
	files_updated += dir_util.copy_tree("images/", final_images_path, update=1)
	print("Copied (if newer):")
	for f in files_updated:
		print "\t" + f
	return 0

	
def main(argv = None):
	if argv is None:
		argv = sys.argv
		
	if not path.exists("../hsm.wiki"):
		print("Must be run from hsm.wiki/ directory")
		return -1
		
	generate_root_toc()
	generate_root_sidebar()
		
	for source_md_filespec in MD_FILES:
		generate_sidebar(source_md_filespec)
		
	generate_single_page_book()	
	# generate_and_copy_single_page_html_book()
	
if __name__ == "__main__":
	sys.exit(main())
