# Author: Antonio Maiorano (amaiorano@gmail.com)
# Script to generate the _Sidebar.md files for each chapter of the HSM book.
# Run from root of hsm.wiki folder: python tools/generate-sidebars.py

import os
import sys
import re
from subprocess import *

MD_TO_TOC_CMD = "python ../md-to-toc/md-to-toc.py"
	
SIDEBAR_HEADER = """#### Wiki ####
- [Home](Home)

#### Book ####
- [Chapter 1. Getting Started](Chapter-1.-Getting-Started)
- [Chapter 2. The Basics](Chapter-2.-The-Basics)
- [Chapter 3. The H in HSM](Chapter-3.-The-H-in-HSM)
- [Chapter 4. Advanced Techniques](Chapter-4.-Advanced-Techniques)

#### Table of Contents ####
"""

def generate_sidebar(source_md_filespec, sidebar_filespec):
	output = Popen(MD_TO_TOC_CMD + " " + source_md_filespec, shell=True, stdout=PIPE, universal_newlines=True).communicate()[0]
	file = open(sidebar_filespec, 'w')
	file.write(SIDEBAR_HEADER)
	file.write(output)
	file.close()	

def main(argv = None):
	if argv is None:
		argv = sys.argv

	generate_sidebar("ch1/Chapter-1.-Getting-Started.md", "ch1/_Sidebar.md")
	generate_sidebar("ch2/Chapter-2.-The-Basics.md", "ch2/_Sidebar.md")
	generate_sidebar("ch3/Chapter-3.-The-H-in-HSM.md", "ch3/_Sidebar.md")
	generate_sidebar("ch4/Chapter-4.-Advanced-Techniques.md", "ch4/_Sidebar.md")
	
if __name__ == "__main__":
	sys.exit(main())
