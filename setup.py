from setuptools import setup, find_packages
from typing import List
import sys

def get_requirements(filepath)->List[str]:
    '''
    This function will return list of required libraries
    '''
    try:
        requirement_list:List[str] = []
        with open(filepath,"r") as file_obj:
            lines = file_obj.readlines()
            requirement_lines = [req.replace("\n","") for req in lines]
            for line in requirement_lines:
                requirement = line.strip()
                if requirement != "-e .":
                    requirement_list.append(requirement)
        return requirement_list
    except FileNotFoundError:
        print("requirements.txt file not found")
        
print(get_requirements("requirements.txt"))
    
    
    
setup(
    name="NetworkSecurity",
    version="1.0.0",
    author="Om Ratnaparkhe",
    author_email="ratnaparakheom04@gmail.com",
    packages=find_packages(),
    install_requires=get_requirements("requirements.txt")
)