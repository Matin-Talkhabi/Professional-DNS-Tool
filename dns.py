import subprocess
import time

# ANSI colors for terminal
class color:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

# Iranian DNS servers with names
dns_options = {
    "1": ("Asiatech DNS", "178.22.122.100"),
    "2": ("ParsOnline DNS", "185.51.200.2"),
    "3": ("Shatel DNS", "185.55.84.100"),
    "4": ("Afranet DNS", "178.22.122.250")
}


INTERFACE_NAME = "Ethernet"

def get_current_dns(interface):
    try:
        output = subprocess.check_output(
            f'netsh interface ipv4 show dnsservers name="{interface}"',
            shell=True, text=True, encoding="utf-8"
        )
        return output
    except subprocess.CalledProcessError:
        return "Unable to fetch current DNS."

def set_dns(interface, dns_list):
    print(f"{color.OKGREEN}🌐 Applying DNS: {', '.join(dns_list)}{color.ENDC}")
    subprocess.run(f'netsh interface ipv4 set dnsservers name="{interface}" static {dns_list[0]} primary', shell=True)
    for index, dns in enumerate(dns_list[1:], start=2):
        subprocess.run(f'netsh interface ipv4 add dnsservers name="{interface}" {dns} index={index}', shell=True)
    print(f"{color.OKGREEN}✅ DNS applied successfully!{color.ENDC}")

def clear_dns(interface):
    subprocess.run(f'netsh interface ipv4 set dnsservers name="{interface}" dhcp', shell=True)
    print(f"{color.OKCYAN}♻️ DNS cleared (automatic){color.ENDC}")

def ping_dns(dns):
    try:
        output = subprocess.check_output(f'ping -n 2 {dns}', shell=True, text=True)
        lines = output.splitlines()
        for line in lines:
            if "Average" in line:
                avg_time = line.split("Average = ")[1]
                return avg_time
        return "N/A"
    except subprocess.CalledProcessError:
        return "N/A"

def check_dns_speed():
    print(f"\n{color.BOLD}⏱ Checking DNS speed...{color.ENDC}")
    results = []
    for key, (name, ip) in dns_options.items():
        print(f"Pinging {name} ({ip})...", end=" ")
        avg = ping_dns(ip)
        print(f"{color.OKBLUE}{avg}{color.ENDC}")
        results.append((name, ip, avg))
    return results

def show_menu():
    print(f"\n{color.HEADER}===== Professional DNS Tool ====={color.ENDC}")
    print(f"{color.OKCYAN}Current DNS Servers:{color.ENDC}")
    print(get_current_dns(INTERFACE_NAME))
    print("\nOptions:")
    for key, (name, ip) in dns_options.items():
        print(f"{key}. {name} ({ip})")
    print("a. Apply all DNS")
    print("c. Clear DNS (automatic)")
    print("s. Speed test DNS")
    print("q. Quit")
    choice = input("\nEnter your choice: ").lower()
    return choice

def main():
    while True:
        choice = show_menu()
        if choice in dns_options:
            set_dns(INTERFACE_NAME, [dns_options[choice][1]])
        elif choice == "a":
            set_dns(INTERFACE_NAME, [dns for name, dns in dns_options.values()])
        elif choice == "c":
            clear_dns(INTERFACE_NAME)
        elif choice == "s":
            check_dns_speed()
        elif choice == "q":
            print(f"{color.BOLD}👋 Exiting...{color.ENDC}")
            break
        else:
            print(f"{color.WARNING}⚠️ Invalid choice, try again!{color.ENDC}")

if __name__ == "__main__":
    main()
