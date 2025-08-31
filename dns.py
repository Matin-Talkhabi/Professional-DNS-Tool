import subprocess
import time
import re
from operator import itemgetter

class color:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

# DNS servers with real names
dns_options = {
    "1": ("Asiatech DNS", "178.22.122.100"),
    "2": ("ParsOnline DNS", "185.51.200.2"),
    "3": ("Shatel DNS", "185.55.84.100"),
    "4": ("Afranet DNS", "178.22.122.250"),
    "5": ("Electro DNS", "46.32.123.4"),
    "6": ("Shecan / Shakdan DNS", "178.22.122.115"),
    "7": ("Google DNS", "8.8.8.8"),
    "8": ("Cloudflare DNS", "1.1.1.1")
}

def get_network_interfaces():
    """Get available network interfaces"""
    try:
        output = subprocess.check_output('netsh interface show interface', shell=True, text=True, encoding="utf-8")
        interfaces = []
        for line in output.splitlines():
            if "Enabled" in line and "Connected" in line:
                # Extract interface name (usually between "Enabled" and "Connected")
                parts = line.split()
                if len(parts) >= 4:
                    # Find the interface name (usually the longest part)
                    interface_name = max(parts, key=len)
                    if interface_name not in ["Enabled", "Connected", "Dedicated"]:
                        interfaces.append(interface_name)
        return interfaces
    except subprocess.CalledProcessError:
        return ["Ethernet"]  # Fallback

def get_current_dns(interface):
    try:
        output = subprocess.check_output(
            f'netsh interface ipv4 show dnsservers name="{interface}"',
            shell=True, text=True, encoding="utf-8"
        )
        return output
    except subprocess.CalledProcessError:
        return "Unable to fetch current DNS."

def set_dns(interface, preferred_dns, alternate_dns=None):
    try:
        print(f"{color.OKGREEN}🌐 Applying Preferred DNS: {preferred_dns}{color.ENDC}")
        result = subprocess.run(
            f'netsh interface ipv4 set dnsservers name="{interface}" static {preferred_dns} primary', 
            shell=True, 
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            print(f"{color.FAIL}❌ Failed to set primary DNS: {result.stderr}{color.ENDC}")
            return False
            
        if alternate_dns:
            print(f"{color.OKGREEN}🌐 Applying Alternate DNS: {alternate_dns}{color.ENDC}")
            result = subprocess.run(
                f'netsh interface ipv4 add dnsservers name="{interface}" {alternate_dns} index=2', 
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print(f"{color.WARNING}⚠️ Failed to set alternate DNS: {result.stderr}{color.ENDC}")
                # Primary DNS was set successfully, so we continue
                
        print(f"{color.OKGREEN}✅ DNS applied successfully!{color.ENDC}")
        return True
        
    except Exception as e:
        print(f"{color.FAIL}❌ Error setting DNS: {str(e)}{color.ENDC}")
        return False

def clear_dns(interface):
    try:
        result = subprocess.run(
            f'netsh interface ipv4 set dnsservers name="{interface}" dhcp', 
            shell=True,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(f"{color.OKCYAN}♻️ DNS cleared (automatic){color.ENDC}")
            return True
        else:
            print(f"{color.FAIL}❌ Failed to clear DNS: {result.stderr}{color.ENDC}")
            return False
            
    except Exception as e:
        print(f"{color.FAIL}❌ Error clearing DNS: {str(e)}{color.ENDC}")
        return False

def ping_dns(dns):
    """Test DNS response time using ping"""
    try:
        # Use more ping packets and longer timeout for better accuracy
        output = subprocess.check_output(
            f'ping -n 4 -w 2000 {dns}', 
            shell=True, 
            text=True,
            stderr=subprocess.STDOUT
        )
        
        # Parse ping output more carefully
        lines = output.splitlines()
        times = []
        
        for line in lines:
            if "time=" in line and "ms" in line:
                try:
                    # Extract time from lines like "Reply from 8.8.8.8: bytes=32 time=15ms TTL=113"
                    time_part = line.split("time=")[1].split("ms")[0]
                    time_value = int(time_part.strip())
                    times.append(time_value)
                except (IndexError, ValueError):
                    continue
        
        if times:
            # Calculate average from all successful pings
            avg_time = sum(times) / len(times)
            return round(avg_time)
        
        # Fallback: try to find "Average" line
        for line in lines:
            if "Average" in line and "ms" in line:
                try:
                    avg_match = re.search(r'Average = (\d+)ms', line)
                    if avg_match:
                        return int(avg_match.group(1))
                    
                    # Alternative format
                    avg_time = line.split("Average = ")[1].split("ms")[0]
                    return int(avg_time.strip())
                except (IndexError, ValueError):
                    continue
        
        return None
        
    except subprocess.CalledProcessError:
        # DNS server is unreachable
        return None
    except Exception as e:
        print(f"{color.WARNING}Warning: Error pinging {dns}: {str(e)}{color.ENDC}")
        return None

def test_dns_resolution(dns_server):
    """Test DNS resolution speed using nslookup (more accurate for DNS testing)"""
    try:
        import time as time_module
        
        # Test domain to resolve
        test_domain = "google.com"
        
        start_time = time_module.time()
        result = subprocess.run(
            f'nslookup {test_domain} {dns_server}',
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        end_time = time_module.time()
        
        if result.returncode == 0:
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            return round(response_time)
        else:
            return None
            
    except subprocess.TimeoutExpired:
        return None
    except Exception as e:
        return None

def check_dns_speed(exclude_ip=None, use_nslookup=True):
    results = []
    print(f"{color.OKCYAN}🔍 Testing DNS speeds...{color.ENDC}")
    
    for key, (name, ip) in dns_options.items():
        if ip == exclude_ip:
            continue
            
        print(f"  Testing {name}...", end=" ")
        
        if use_nslookup:
            # Use nslookup for more accurate DNS testing
            avg = test_dns_resolution(ip)
            if avg is None:
                # Fallback to ping if nslookup fails
                avg = ping_dns(ip)
        else:
            # Use ping for network latency testing
            avg = ping_dns(ip)
        
        if avg is not None:
            results.append((name, ip, avg))
            print(f"{color.OKGREEN}{avg}ms{color.ENDC}")
        else:
            results.append((name, ip, float('inf')))
            print(f"{color.FAIL}Unreachable{color.ENDC}")
    
    results.sort(key=itemgetter(2))
    return results

def show_menu():
    # Get available interfaces
    interfaces = get_network_interfaces()
    current_interface = interfaces[0] if interfaces else "Ethernet"
    
    print(f"\n{color.HEADER}===== Professional DNS Tool ====={color.ENDC}")
    print(f"{color.OKCYAN}Current Interface: {current_interface}{color.ENDC}")
    print(f"{color.OKCYAN}Current DNS Servers:{color.ENDC}")
    print(get_current_dns(current_interface))
    print("\nOptions:")
    for key, (name, ip) in dns_options.items():
        print(f"{key}. {name} ({ip})")
    print("a. Apply all DNS")
    print("c. Clear DNS (automatic)")
    print("s. Speed test DNS and rank (nslookup)")
    print("p. Speed test DNS and rank (ping)")
    print("b. Apply Best DNS based on speed")
    print("i. Change network interface")
    print("q. Quit")
    choice = input("\nEnter your choice: ").lower()
    return choice, current_interface

def main():
    best_dns_cache = []
    interfaces = get_network_interfaces()
    current_interface = interfaces[0] if interfaces else "Ethernet"
    
    while True:
        choice, current_interface = show_menu()
        
        if choice in dns_options:
            selected_ip = dns_options[choice][1]
            # پیدا کردن سریع‌ترین DNS دیگر برای Alternate
            other_dns = check_dns_speed(exclude_ip=selected_ip)
            alternate_ip = other_dns[0][1] if other_dns else None
            set_dns(current_interface, selected_ip, alternate_ip)
            
        elif choice == "a":
            all_ips = [dns for name, dns in dns_options.values()]
            set_dns(current_interface, all_ips[0], all_ips[1] if len(all_ips) > 1 else None)
            
        elif choice == "c":
            clear_dns(current_interface)
            
        elif choice == "s":
            results = check_dns_speed(use_nslookup=True)
            print(f"\n{color.BOLD}🏆 DNS Speed Ranking (nslookup):{color.ENDC}")
            for rank, (name, ip, ping_time) in enumerate(results, start=1):
                if ping_time != float('inf'):
                    display_ping = f"{ping_time} ms"
                    color_code = color.OKGREEN if rank <= 3 else color.OKCYAN
                else:
                    display_ping = "N/A"
                    color_code = color.FAIL
                print(f"{rank}. {color_code}{name} ({ip}) → {display_ping}{color.ENDC}")
                
        elif choice == "p":
            results = check_dns_speed(use_nslookup=False)
            print(f"\n{color.BOLD}🏆 DNS Speed Ranking (ping):{color.ENDC}")
            for rank, (name, ip, ping_time) in enumerate(results, start=1):
                if ping_time != float('inf'):
                    display_ping = f"{ping_time} ms"
                    color_code = color.OKGREEN if rank <= 3 else color.OKCYAN
                else:
                    display_ping = "N/A"
                    color_code = color.FAIL
                print(f"{rank}. {color_code}{name} ({ip}) → {display_ping}{color.ENDC}")
                
        elif choice == "b":
            if not best_dns_cache:
                best_dns_cache = check_dns_speed(use_nslookup=True)
            fastest_dns_ip = best_dns_cache[0][1]
            other_dns = best_dns_cache[1][1] if len(best_dns_cache) > 1 else None
            set_dns(current_interface, fastest_dns_ip, other_dns)
            
        elif choice == "i":
            if len(interfaces) > 1:
                print(f"\n{color.OKCYAN}Available interfaces:{color.ENDC}")
                for i, interface in enumerate(interfaces):
                    print(f"{i+1}. {interface}")
                try:
                    selection = int(input("Select interface number: ")) - 1
                    if 0 <= selection < len(interfaces):
                        current_interface = interfaces[selection]
                        print(f"{color.OKGREEN}✅ Interface changed to: {current_interface}{color.ENDC}")
                    else:
                        print(f"{color.WARNING}⚠️ Invalid selection{color.ENDC}")
                except ValueError:
                    print(f"{color.WARNING}⚠️ Please enter a valid number{color.ENDC}")
            else:
                print(f"{color.WARNING}⚠️ Only one interface available: {current_interface}{color.ENDC}")
                
        elif choice == "q":
            print(f"{color.BOLD}👋 Exiting...{color.ENDC}")
            break
            
        else:
            print(f"{color.WARNING}⚠️ Invalid choice, try again!{color.ENDC}")
        
        # Wait a moment before showing menu again
        time.sleep(1)

if __name__ == "__main__":
    main()
