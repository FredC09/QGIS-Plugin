from tkinter import *
from tkinter import ttk
from tkinter import messagebox
import subprocess
import sys
import textwrap
from pathlib import Path

from database import connect_database, verify_password, hash_password





def login():
    username = username_login_entry.get().strip()
    password = password_login_entry.get()


    # Validate input first
    if not username or not password:
        messagebox.showwarning("Missing details", "Please enter both username and password.")
        return

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT password_hash FROM users WHERE username = %s",
            (username,)
        )

        user = cursor.fetchone()

        if user and verify_password(password, user[0]):
            frame1.pack_forget()
            frame2.pack()
        else:
            messagebox.showerror("Login failed", "Incorrect username or password.")

    except Exception as error:
        messagebox.showerror("Database error", str(error))

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

def sign_up():
    print("Sign up button clicked")

    username = username_sign_up_entry.get().strip()
    password = password_sign_up_entry.get()


    # Validate input first
    if not username or not password:
        messagebox.showwarning("Missing details", "Please enter both username and password.")
        return

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor()


        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (username, hash_password(password))
        )
        connection.commit()


        messagebox.showinfo("Sign up successful", "Your account has been created.")

    except Exception as error:
        messagebox.showerror("Database error", str(error))

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()




def generate_report():
    import base64
    from tkinter import filedialog


    # validate the values 
    try:
        longitude = float(longitude_entry.get().strip()) # Convert longitude to float
        latitude = float(latitude_entry.get().strip()) # Convert latitude to float
    except ValueError:
        messagebox.showerror("Invalid coordinates", "Enter numeric longitude and latitude.")
        return

    # Validate coordinates
    if not -10 <= longitude <= 3 or not 49 <= latitude <= 62:
        messagebox.showerror("Invalid coordinates", "Longitude must be between -10 and 3, and latitude between 49 and 62.") 
        return

    qgis_python = Path(r"C:\Program Files\QGIS 3.44.13\bin\python-qgis-ltr.bat") # Path to the QGIS Python 
    project_path = Path(r"C:\Users\Fredd\OneDrive\Documents\Freddy\Aquifer Energy\QGIS\Test Project.qgz") # Path to the QGIS project file
    plugins_path = Path(r"C:\Users\Fredd\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins") # Path to the QGIS plugins directory

    # Prompt the user to select an output file path for the report
    output_file = filedialog.asksaveasfilename(
        parent=window,
        title="Save report",
        initialdir=r"C:\Users\Fredd\Downloads",
        defaultextension=".docx",
        filetypes=(("Word document", "*.docx"),),
        confirmoverwrite=True,
    )
    if not output_file:
        return
    
    output_path = Path(output_file)

    # Python code to run inside QGIS 
    qgis_code = textwrap.dedent(f"""
        import sys
        from pathlib import Path
        from qgis.core import QgsApplication, QgsProject

        app = QgsApplication([], False) # Initialise QGIS application
        app.initQgis() # Initialise QGIS resources

        try:
            project = QgsProject.instance() # Load the QGIS project
            if not project.read({str(project_path)!r}):
                raise RuntimeError("QGIS could not open the project.")

            sys.path.insert(0, {str(plugins_path)!r})
            from layers.Layers import Layers

            output_file = Path({str(output_path)!r})
            
            Layers(None).run(
                coordinates=({longitude!r}, {latitude!r}),
                output_path=str(output_file),
            )

            if not output_file.is_file():
                raise RuntimeError("Report was not created")

            print("Report created: " + str(output_file), flush=True)
        finally:
            app.exitQgis() # Close QGIS
    """)

    # Base64 keeps the multiline script intact when passed through Pythons -c argument
    encoded_code = base64.b64encode(qgis_code.encode("utf-8")).decode("ascii")
    qgis_command = (
        "import base64; "
        f"exec(compile(base64.b64decode('{encoded_code}').decode('utf-8'), "
        "'<app-qgis>', 'exec'))"
    )

    try:
        # check QGIS output for errors
        result = subprocess.run(
            [str(qgis_python), "-c", qgis_command],
            creationflags=subprocess.CREATE_NO_WINDOW, # Hide the QGIS console window
            capture_output=True,
            text=True,
            timeout=600, # 10 minutes
        )

    # Show time out error
    except (subprocess.TimeoutExpired):
        messagebox.showerror("Report error", "Time out error: took longer than 10 minutes to generate and was stopped.")
        return

    # Show error if QGIS could not be started
    except OSError as error:
        messagebox.showerror("Report error", f"Could not start QGIS: {error}")
        return

    # Show message if the return code is not 0 meaning thers an error
    if result.returncode != 0:
        error_message = result.stderr.strip() or result.stdout.strip()
        messagebox.showerror("Report error", error_message)

    
    # Show message if the report file is not in the expected location
    elif not output_path.is_file():
        messagebox.showerror("Report error", f"{result.stderr.strip() or '(no stderr)'}")

    # Show message if the report was successfully created
    else:
        report_message = result.stdout.strip() or ("Report saved to:\n" + str(output_path))
        messagebox.showinfo("Report complete", report_message)


window = Tk()
window.title("Aquifer Energy")

icon = PhotoImage(file="images/logo.png") # Load the icon image
window.iconphoto(True, icon) # Set the window icon

frame1 = Frame(window) # Create a frame to hold the widgets
frame1.pack()

login_frame = LabelFrame(frame1, text = "Login") 
login_frame.grid(row = 0, column = 0, padx = 30, pady = 30)


username_login_label = Label(login_frame, text = "Username")
username_login_label.grid(row = 0, column = 0)
password_login_label = Label(login_frame, text = "Password")
password_login_label.grid(row = 2, column = 0)

username_login_entry = Entry(login_frame)
password_login_entry = Entry(login_frame, show = "*")
username_login_entry.grid(row = 1, column = 0)
password_login_entry.grid(row = 3, column = 0)


# Button

enter_data_login_button = Button(frame1, text = "Enter Data", command = login)
enter_data_login_button.grid(row = 1, column = 0, padx = 30, pady = 0)
sign_up_button = Button(frame1, text = "Sign Up", command = lambda: [frame1.pack_forget(), frame3.pack()])
sign_up_button.grid(row = 3, column = 0, sticky = "news", padx = 20, pady = 20)


frame2 = Frame(window)
Label(frame2, text="Enter coordinates (EPSG:4277)").pack(padx=30, pady=10)

Label(frame2, text="Longitude (X)").pack()
longitude_entry = Entry(frame2)
longitude_entry.pack(padx=20, pady=(0, 10))

Label(frame2, text="Latitude (Y)").pack()
latitude_entry = Entry(frame2)
latitude_entry.pack(padx=20, pady=(0, 10))

Button(frame2, text = "Generate Report", command = generate_report).pack(padx=20, pady=10)


frame3 = Frame(window)
sign_up_frame = LabelFrame(frame3, text = "Sign up")
sign_up_frame.grid(row = 0, column = 0, padx = 30, pady = 10)

username_sign_up_label = Label(sign_up_frame, text = "Username")
username_sign_up_label.grid(row = 0, column = 0)
password_sign_up_label = Label(sign_up_frame, text = "Password")
password_sign_up_label.grid(row = 2, column = 0)

username_sign_up_entry = Entry(sign_up_frame)
username_sign_up_entry.grid(row = 1, column = 0)
password_sign_up_entry = Entry(sign_up_frame, show = "*")
password_sign_up_entry.grid(row = 3, column = 0)

enter_data_sign_up = Button(frame3, text = "Enter Data", command = sign_up)
enter_data_sign_up.grid(row = 1, column = 0, padx=20, pady=20)


login_button = Button(frame3, text = "Back to Login", command = lambda: [frame3.pack_forget(), frame1.pack()]) 
login_button.grid(row = 2, column = 0, padx=20, pady=20)




window.mainloop() 
