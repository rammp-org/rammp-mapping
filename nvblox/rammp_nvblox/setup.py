from setuptools import setup

package_name = "rammp_nvblox"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", ["config/nvblox.yaml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="William Emfinger",
    maintainer_email="waemfinger@gmail.com",
    description="RAMMP's nvblox: colour relay, settings and start script",
    license="Proprietary",
    tests_require=["pytest"],
    entry_points={"console_scripts": ["color_relay = rammp_nvblox.color_relay:main"]},
)
