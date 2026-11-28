import os
import mysql.connector
from flask import Flask,render_template,request,redirect,session,flash
app=Flask(__name__)
app.secret_key="skincare_secret_key"
def db():
    return mysql.connector.connect(host="localhost",user="root",password="Sufiya123",database="sufiyaadb")
def track(page):
    if "user_id" not in session:return
    con=db();cur=con.cursor()
    cur.execute("INSERT INTO page_history(user_id,page) VALUES(%s,%s)",(session["user_id"],page))
    con.commit();cur.close();con.close()
@app.route("/")
def home():return render_template("welcome.html")
@app.route("/signup",methods=["GET","POST"])
def signup():
    if request.method=="POST":
        name=request.form["name"];email=request.form["email"];password=request.form["password"]
        if password!=request.form["confirm"]:
            flash("Passwords do not match!");return redirect("/signup")
        con=db();cur=con.cursor()
        cur.execute("SELECT id FROM users WHERE email=%s",(email,))
        if cur.fetchone():
            cur.close();con.close();flash("Email already registered!");return redirect("/signup")
        cur.execute("INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",(name,email,password))
        con.commit();cur.close();con.close();flash("Account Created Successfully!");return redirect("/login")
    return render_template("signup.html")
@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=request.form["email"];password=request.form["password"];con=db();cur=con.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s",(email,password));user=cur.fetchone();cur.close();con.close()
        if user:
            session["user"]=user[1];session["user_id"]=user[0];return redirect("/dashboard")
        flash("Invalid Email or Password!")
    return render_template("login.html")
@app.route("/dashboard")
def dashboard():
    if "user" not in session:return redirect("/login")
    track("dashboard");return render_template("dashboard.html",username=session["user"])
@app.route("/morning")
def morning():
    if "user" not in session:return redirect("/login")
    track("morning");return render_template("morning.html")
@app.route("/night")
def night():
    if "user" not in session:return redirect("/login")
    track("night");return render_template("night.html")
@app.route("/generate",methods=["GET","POST"])
def generate():
    if "user" not in session:return redirect("/login")
    if request.method=="GET":
        track("generate");return render_template("generate.html")
    name=request.form.get("name");age=request.form.get("age");gender=request.form.get("gender");skin_type=request.form.get("skin_type");concern=request.form.get("concern");stress=request.form.get("stress")
    con=db();cur=con.cursor()
    cur.execute("INSERT INTO reports(user_id,name,age,gender,skin_type,concern,stress) VALUES(%s,%s,%s,%s,%s,%s,%s)",(session["user_id"],name,age,gender,skin_type,concern,stress))
    con.commit();cur.close();con.close();track("result")
    return render_template("result.html",name=name,age=age,gender=gender,skin_type=skin_type,concern=concern,stress=stress)
@app.route("/report")
def report():
    if "user_id" not in session:return redirect("/login")
    track("report");con=db();cur=con.cursor(dictionary=True);uid=session["user_id"]
    cur.execute("SELECT * FROM reports WHERE user_id=%s ORDER BY created_at DESC",(uid,));reports=cur.fetchall()
    cur.execute("SELECT page,COUNT(*) AS total FROM page_history WHERE user_id=%s GROUP BY page ORDER BY total DESC",(uid,));page_views=cur.fetchall()
    cur.execute("SELECT * FROM routine_history WHERE user_id=%s ORDER BY created_at DESC",(uid,));routines=cur.fetchall()
    cur.close();con.close()
    return render_template("report.html",reports=reports,page_views=page_views,routines=routines)
@app.route("/routine/add",methods=["POST"])
def add_routine():
    if "user_id" not in session:return redirect("/login")
    name=request.form.get("routine_name");time=request.form.get("time_of_day");steps=request.form.get("steps");skin=request.form.get("skin_type");concern=request.form.get("concern")
    if not name:
        flash("Routine name is required!");return redirect("/report")
    con=db();cur=con.cursor()
    cur.execute("INSERT INTO routine_history(user_id,routine_name,time_of_day,steps,skin_type,concern) VALUES(%s,%s,%s,%s,%s,%s)",(session["user_id"],name,time,steps,skin,concern))
    con.commit();cur.close();con.close();flash("Routine added successfully!");return redirect("/report")
@app.route("/routine/edit/<int:id>",methods=["GET","POST"])
def edit_routine(id):
    if "user_id" not in session:return redirect("/login")
    con=db()
    if request.method=="POST":
        name=request.form.get("routine_name");time=request.form.get("time_of_day");steps=request.form.get("steps");skin=request.form.get("skin_type");concern=request.form.get("concern")
        cur=con.cursor()
        cur.execute("UPDATE routine_history SET routine_name=%s,time_of_day=%s,steps=%s,skin_type=%s,concern=%s WHERE id=%s AND user_id=%s",(name,time,steps,skin,concern,id,session["user_id"]))
        con.commit();cur.close();con.close();flash("Routine updated successfully!");return redirect("/report")
    cur=con.cursor(dictionary=True);cur.execute("SELECT * FROM routine_history WHERE id=%s AND user_id=%s",(id,session["user_id"]));routine=cur.fetchone();cur.close();con.close()
    if not routine:flash("Routine not found!");return redirect("/report")
    return render_template("edit_routine.html",routine=routine)
@app.route("/routine/delete/<int:id>",methods=["POST"])
def delete_routine(id):
    if "user_id" not in session:return redirect("/login")
    con=db();cur=con.cursor()
    cur.execute("DELETE FROM routine_history WHERE id=%s AND user_id=%s",(id,session["user_id"]))
    con.commit();cur.close();con.close();flash("Routine deleted successfully!");return redirect("/report")
@app.route("/profile")
def profile():
    if "user_id" not in session:return redirect("/login")
    track("profile");con=db();cur=con.cursor(dictionary=True);cur.execute("SELECT * FROM users WHERE id=%s",(session["user_id"],));user=cur.fetchone();cur.close();con.close();return render_template("profile.html",user=user)
@app.route("/skin-analysis")
def skin_analysis():
    return render_template("skin_analysis.html")
@app.route("/report/delete/<int:id>",methods=["POST"])
def delete_report(id):
    if "user_id" not in session:
        return redirect("/login")
    con=db()
    cur=con.cursor()
    cur.execute("DELETE FROM reports WHERE id=%s AND user_id=%s",(id,session["user_id"]))
    con.commit()
    cur.close()
    con.close()
    flash("Report deleted successfully!")
    return redirect("/report")
@app.route("/report/edit/<int:id>",methods=["GET","POST"])
def edit_report(id):
    if "user_id" not in session:
        return redirect("/login")
    con=db()
    cur=con.cursor(dictionary=True)
    if request.method=="POST":
        cur.execute("""
        UPDATE reports SET name=%s,age=%s,gender=%s,skin_type=%s,concern=%s,stress=%s
        WHERE id=%s AND user_id=%s
        """,(request.form["name"],request.form["age"],request.form["gender"],request.form["skin_type"],request.form["concern"],request.form["stress"],id,session["user_id"]))
        con.commit()
        cur.close()
        con.close()
        flash("Report updated!")
        return redirect("/report")
    cur.execute("SELECT * FROM reports WHERE id=%s AND user_id=%s",(id,session["user_id"]))
    report=cur.fetchone()
    cur.close()
    con.close()
    return render_template("edit_report.html",report=report)
@app.route("/logout")
def logout():
    session.clear();flash("Logged Out Successfully!");return redirect("/")
@app.route("/test")
def test():return os.listdir("static")
if __name__=="__main__":app.run(debug=True)