# Author: Antonio Maiorano (amaiorano@gmail.com)
# Script to generate the _Sidebar.md files for each chapter of the HSM book.
# Run from root of hsm.wiki folder: python tools/generate-sidebars.py

import os
import sys
import re
from subprocess import *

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
- [Chapter 1. Getting Started](Chapter-1.-Getting-Started)
- [Chapter 2. The Basics](Chapter-2.-The-Basics)
- [Chapter 3. The H in HSM](Chapter-3.-The-H-in-HSM)
- [Chapter 4. Advanced Techniques](Chapter-4.-Advanced-Techniques)
- [Chapter 5. Best Practices](Chapter-5.-Best-Practices)
"""

SIDEBAR_TOC_HEADER = """\

#### Table of Contents ####
"""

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

	
def main(argv = None):
	if argv is None:
		argv = sys.argv
		
	generate_root_sidebar()
		
	for source_md_filespec in MD_FILES:
		generate_sidebar(source_md_filespec)
	
if __name__ == "__main__":
	sys.exit(main())
