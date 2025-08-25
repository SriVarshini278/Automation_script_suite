from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import smtplib
import time
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Dict

import psutil
import streamlit as st
from dotenv import load_dotenv

# Configuration
CONFIG_FILE = Path("config.json")
DEFAULT_SOURCE_DIR = Path.home() / "Downloads"  # More sensible default
DEFAULT_TARGET_DIR = Path.home() / "Organized_Files"

def load_config() -> Dict[str, Any]:
    """Load and validate configuration from config.json with helpful error messages."""
    if not CONFIG_FILE.exists():
        print(f" Configuration file not found: {CONFIG_FILE}")
        print("Please create a config.json file based on config.json.example")
        raise FileNotFoundError(f"Missing {CONFIG_FILE}. Copy config.json.example -> config.json and fill values.")

    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as fh:
            config = json.load(fh)
    except json.JSONDecodeError as e:
        print(f" Error parsing config.json: {e}")
        print("Please check your config.json file for valid JSON syntax.")
        raise

    # Validate required sections
    required_sections = ["file_organizer", "email", "monitor"]
    for section in required_sections:
        if section not in config:
            print(f" Missing '{section}' section in config.json")
            raise ValueError(f"Missing '{section}' section in config.json")
    
    return config

def setup_logging(level: str = "INFO") -> None:
    """Configure logging with a consistent format."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

def organize_files(source_dir: str, target_dir: str, dry_run: bool = False) -> None:
    """
    Organize files from source to target directory with helpful feedback.
    
    Args:
        source_dir: Directory to organize files from
        target_dir: Directory to move files to
        dry_run: If True, only show what would be done without actually moving files
    """
    # Convert to Path objects for better handling
    source_path = Path(source_dir)
    target_path = Path(target_dir)
    
    # Check if source directory exists
    if not source_path.exists():
        logging.error(f"Source directory does not exist: {source_path}")
        print(f" Source directory not found: {source_path}")
        print("Please create this directory or update config.json with a valid path")
        return
    
    # Create target directory if it doesn't exist
    target_path.mkdir(parents=True, exist_ok=True)
    
    moved_count = 0
    skipped_count = 0
    
    for filename in os.listdir(source_path):
        source_file = source_path / filename
        
        if source_file.is_file():
            target_file = target_path / filename
            
            if dry_run:
                logging.info(f"Would move {source_file} to {target_file}")
                print(f" Would move: {filename}")
            else:
                try:
                    shutil.move(str(source_file), str(target_file))
                    logging.info(f"Moved {source_file} to {target_file}")
                    print(f" Moved: {filename}")
                    moved_count += 1
                except Exception as e:
                    logging.error(f"Failed to move {source_file}: {e}")
                    print(f"Failed to move {filename}: {e}")
                    skipped_count += 1
    
    if dry_run:
        print(f"Dry run complete. Would move {moved_count} files, skip {skipped_count} files.")
    else:
        print(f"Organization complete! Moved {moved_count} files, skipped {skipped_count} files.")
    logging.info(f"Organized files from {source_path} to {target_path}")

def send_email(sender: str, password: str, recipient: str, subject: str, body: str, 
               smtp_server: str, port: int) -> None:
    """
    Send an email using SMTP with improved error handling.
    
    Args:
        sender: Email address of the sender
        password: Password or app password for the sender email
        recipient: Email address of the recipient
        subject: Subject of the email
        body: Body content of the email
        smtp_server: SMTP server address
        port: SMTP server port
    """
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = recipient

    try:
        with smtplib.SMTP(smtp_server, port) as server:
            server.starttls()
            server.login(sender, password)
            server.send_message(msg)
        logging.info(f"Email sent to {recipient}")
        print(f"📧 Email successfully sent to {recipient}")
    except smtplib.SMTPAuthenticationError as e:
        error_msg = f"Authentication failed: {e}. Check username, App Password, and email security settings."
        logging.error(error_msg)
        print(f"❌ {error_msg}")
        raise
    except Exception as e:
        error_msg = f"Failed to send email: {e}"
        logging.error(error_msg)
        print(f" {error_msg}")
        raise

def monitor_loop(interval_seconds: int, cpu_threshold: int, mem_threshold: int, 
                 iterations: int | None = None) -> None:
    """
    Monitor system CPU and memory usage with visual feedback.
    
    Args:
        interval_seconds: Seconds between checks
        cpu_threshold: CPU percentage threshold for warnings
        mem_threshold: Memory percentage threshold for warnings
        iterations: Number of iterations to run (None for infinite)
    """
    print(f"🔍 Starting system monitoring (CPU: {cpu_threshold}%, Memory: {mem_threshold}%)")
    print("Press Ctrl+C to stop monitoring")
    
    i = 0
    try:
        while iterations is None or i < iterations:
            cpu = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory().percent
            
            # Visual indicators
            cpu_icon = "⚠️" if cpu > cpu_threshold else "✅"
            mem_icon = "⚠️" if mem > mem_threshold else "✅"
            
            logging.info(f"CPU: {cpu}%, Memory: {mem}% at {time.ctime()}")
            print(f"{cpu_icon} CPU: {cpu:.1f}% | {mem_icon} Memory: {mem:.1f}%")
            
            if cpu > cpu_threshold:
                logging.warning(f"CPU usage {cpu}% exceeds {cpu_threshold}%")
                print(f"High CPU usage: {cpu}%")
                
            if mem > mem_threshold:
                logging.warning(f"Memory usage {mem}% exceeds {mem_threshold}%")
                print(f" High Memory usage: {mem}%")
                
            time.sleep(interval_seconds)
            i += 1
            
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user")
    except Exception as e:
        logging.error(f"Monitoring error: {e}")
        print(f" Monitoring error: {e}")

def run_dashboard() -> None:
    """Run a Streamlit dashboard with system stats and task status."""
    st.set_page_config(page_title="Automation Suite Dashboard", page_icon=".")
    
    st.title("Automation Suite Dashboard")
    st.write(f"Last updated: {time.ctime()}")
    
    # Display system stats
    st.subheader("System Stats")
    col1, col2 = st.columns(2)
    
    with col1:
        cpu = psutil.cpu_percent()
        st.metric("CPU Usage", f"{cpu}%")
        
    with col2:
        mem = psutil.virtual_memory().percent
        st.metric("Memory Usage", f"{mem}%")
    
    # Disk usage
    st.subheader("💾 Disk Usage")
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            st.write(f"{partition.device} ({partition.mountpoint})")
            st.progress(usage.percent / 100, text=f"{usage.percent}% used")
        except PermissionError:
            # Skip drives that require admin privileges
            continue
    
    # Task status
    st.subheader(" Task Status")
    
    status_col1, status_col2, status_col3 = st.columns(3)
    
    with status_col1:
        if Path("task_status.txt").exists():
            st.success("File Organizer: Completed")
        else:
            st.info("File Organizer: Not run")
    
    with status_col2:
        if Path("email_status.txt").exists():
            st.success("Email: Sent")
        else:
            st.info("Email: Not sent")
    
    with status_col3:
        if Path("monitor_status.txt").exists():
            st.success("Monitor: Running")
        else:
            st.info("Monitor: Not running")
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    
    if st.button("Organize Files Now"):
        try:
            cfg = load_config()
            org_cfg = cfg.get("file_organizer", {})
            source = org_cfg.get("source_dir", DEFAULT_SOURCE_DIR)
            target = org_cfg.get("target_dir", DEFAULT_TARGET_DIR)
            organize_files(source_dir=source, target_dir=target, dry_run=False)
            st.success("Files organized successfully!")
        except Exception as e:
            st.error(f"Error organizing files: {e}")

def main() -> None:
    """Main function to execute automation tasks with user-friendly interface."""
    print(" Welcome to Automation Script Suite!")
    print("=" * 50)
    
    # Load environment variables from .env file
    load_dotenv()
    
    try:
        cfg = load_config()
        setup_logging(cfg.get("logging", {}).get("level", "INFO"))
    except Exception as e:
        print(f" Failed to load configuration: {e}")
        return

    parser = argparse.ArgumentParser(description="Automation Script Suite runner")
    subparsers = parser.add_subparsers(dest="task", help="Task to execute")

    # Organize subparser
    organize_parser = subparsers.add_parser("organize", help="Organize files by type")
    organize_parser.add_argument("--source", help="Override source directory from config")
    organize_parser.add_argument("--target", help="Override target directory from config")
    organize_parser.add_argument("--dry-run", action="store_true", help="Print actions without moving files")

    # Email subparser
    email_parser = subparsers.add_parser("email", help="Send an email")
    email_parser.add_argument("--to", help="Recipient (overrides default_recipient)")
    email_parser.add_argument("--subject", default="Automation Suite", help="Email subject")
    email_parser.add_argument("--body", default="Hello from Automation Suite.", help="Email body")

    # Monitor subparser
    monitor_parser = subparsers.add_parser("monitor", help="Run system monitor loop")
    monitor_parser.add_argument("--interval", type=int, help="Seconds between samples")
    monitor_parser.add_argument("--cpu", type=int, help="CPU threshold percent")
    monitor_parser.add_argument("--mem", type=int, help="Memory threshold percent")
    monitor_parser.add_argument("--iterations", type=int, help="Stop after N loops")

    # Dashboard subparser
    subparsers.add_parser("dashboard", help="Launch the dashboard")

    args = parser.parse_args()

    # If no task is specified, run all tasks
    if not args.task:
        print("No task specified. Running all tasks: organize, email, monitor")
        print("-" * 50)
        
        # File Organizer
        org_cfg = cfg.get("file_organizer", {})
        source = org_cfg.get("source_dir", DEFAULT_SOURCE_DIR)
        target = org_cfg.get("target_dir", DEFAULT_TARGET_DIR)
        
        print(" Organizing files...")
        organize_files(source_dir=source, target_dir=target, dry_run=False)
        Path("task_status.txt").write_text("File organization completed")
        print("-" * 50)

        # Email
        mail_cfg = cfg.get("email", {})
        sender = mail_cfg.get("sender")
        pwd = mail_cfg.get("password") or os.getenv("SMTP_PASS")
        to_addr = mail_cfg.get("default_recipient")
        
        if all([sender, pwd, to_addr]):
            print(" Sending email...")
            try:
                send_email(
                    sender=sender,
                    password=pwd,
                    recipient=to_addr,
                    subject="Automation Suite Report",
                    body="All tasks executed successfully.",
                    smtp_server=mail_cfg.get("smtp_server", "smtp.gmail.com"),
                    port=int(mail_cfg.get("smtp_port", 587)),
                )
                Path("email_status.txt").write_text("Email sent")
            except Exception as e:
                print(f" Failed to send email: {e}")
        else:
            print("Skipping email: incomplete configuration")
        print("-" * 50)

        # Monitor
        mon_cfg = cfg.get("monitor", {})
        print(" Starting system monitoring...")
        Path("monitor_status.txt").write_text("Monitor running")
        monitor_loop(
            interval_seconds=int(mon_cfg.get("interval_seconds", 5)),
            cpu_threshold=int(mon_cfg.get("cpu_threshold_percent", 90)),
            mem_threshold=int(mon_cfg.get("memory_threshold_percent", 85)),
            iterations=3,  # Limited iterations for default run
        )
        print("-" * 50)
        print(" All tasks completed!")

    # Handle specific tasks
    elif args.task == "organize":
        org_cfg = cfg.get("file_organizer", {})
        source = args.source or org_cfg.get("source_dir", DEFAULT_SOURCE_DIR)
        target = args.target or org_cfg.get("target_dir", DEFAULT_TARGET_DIR)
        
        if not source or not target:
            print("Configure file_organizer.source_dir/target_dir or pass --source/--target")
            return
        
        organize_files(source_dir=source, target_dir=target, dry_run=args.dry_run)

    elif args.task == "email":
        mail_cfg = cfg.get("email", {})
        sender = mail_cfg.get("sender")
        pwd = mail_cfg.get("password") or os.getenv("SMTP_PASS")
        to_addr = args.to or mail_cfg.get("default_recipient")
        
        if not all([sender, pwd, to_addr]):
            print(" Email config incomplete. Provide sender/password/default_recipient or CLI --to.")
            return
        
        send_email(
            sender=sender,
            password=pwd,
            recipient=to_addr,
            subject=args.subject,
            body=args.body,
            smtp_server=mail_cfg.get("smtp_server", "smtp.gmail.com"),
            port=int(mail_cfg.get("smtp_port", 587)),
        )

    elif args.task == "monitor":
        mon_cfg = cfg.get("monitor", {})
        monitor_loop(
            interval_seconds=int(args.interval or mon_cfg.get("interval_seconds", 5)),
            cpu_threshold=int(args.cpu or mon_cfg.get("cpu_threshold_percent", 90)),
            mem_threshold=int(args.mem or mon_cfg.get("memory_threshold_percent", 85)),
            iterations=args.iterations,
        )

    elif args.task == "dashboard":
        run_dashboard()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n Operation cancelled by user")
    except Exception as e:
        print(f" Fatal error: {e}")
        logging.exception("Fatal error: %s", e)