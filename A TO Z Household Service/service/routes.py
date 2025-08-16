from service import app
from flask import render_template,request
from service.forms import RegisterForm,Register_Professionl_Form,Loginform,AdminForm,DeleteServiceForm,BookingForm,DeleteCustomerForm,DeleteProfessionalForm,ReviewForm
from service.models import Customer, waiting_list, professional, services, BookedOrder,ConfirmedOrder,Review
from service import db
from flask import redirect,url_for,flash,session
from datetime import datetime
from flask_login import login_user
from flask_login import current_user,login_required,logout_user
from service import bcrypt
import matplotlib
matplotlib.use('Agg')  # Use the Agg backend for rendering
import matplotlib.pyplot as plt
import io
import base64



@app.route("/")
@app.route("/login", methods=["POST", "GET"])

def login():
    form = Loginform()  # Ensure the class name is correct
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        # Attempt to log in as a Customer
        attempted_user = Customer.query.filter_by(fullname=username).first()
        if attempted_user and attempted_user.check_password_correction(attempted_password=password):
            login_user(attempted_user)
            flash(f'Success! You are logged in as {attempted_user.fullname}', category='success')
            session['username'] = attempted_user.fullname
            session['customer_id'] = attempted_user.id  # Set customer_id in session
            return redirect(url_for("home", Customer_id=attempted_user.id))  # Use correct key here

        # Attempt to log in as a Professional
        attempted_professional = professional.query.filter_by(name=username).first()
        if attempted_professional and bcrypt.check_password_hash(attempted_professional.password_hash1, password):
            login_user(attempted_professional)
            flash(f'Success! You are logged in as {attempted_professional.name}', category='success')
            session['username'] = attempted_professional.name
            return redirect(url_for("professional1"))

        # Handle Admin Login
        if username == "admin" and password == "admin":
            session['username'] = 'admin'  # Set session for admin
            return redirect(url_for("admin"))

        # If login fails
        flash("Username and password do not match", category='danger')

    return render_template("login.html", form=form)






@app.route("/psignup",methods=["GET","POST"])
def psignup():
    form = Register_Professionl_Form()
    services_list = services.query.all()
    print("Services List:", services_list)  # Debugging line
    form.service.choices = [serve.service for serve in services_list]
    print(form.service.choices)
    print(form.service.data)
    if form.validate_on_submit():
        print(form.service.data)
        password = form.password1.data
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        professional_to_create =waiting_list(name=form.name.data,
                                             email1=form.email.data,
                                             password_hash1=hashed_password,
                                             date_created=datetime.utcnow(),
                                             description=form.description.data,
                                             service=form.service.data,
                                             experience=form.experience.data
                                             )
        db.session.add(professional_to_create)
        db.session.commit()
        return redirect(url_for("login"))

    if form.errors != {}:
        for err_msg in form.errors.values():
            flash(f'There was a error with creating a user:{err_msg}', category='danger')
    return render_template("professionalsignup.html",form=form)

@app.route("/csignup",methods=["GET","POST"])
def csignup():
    form=RegisterForm()

    if form.validate_on_submit():
        customer_to_create=Customer(email=form.email.data,
                                    password=form.password1.data,
                                    fullname=form.fullname.data,
                                    address=form.Address.data,
                                    pincode=form.pincode.data)
        db.session.add(customer_to_create)
        db.session.commit()
        return redirect(url_for("login"))

    if form.errors != {}:
        for err_msg in form.errors.values():
            flash(f'There was a error with creating a user:{err_msg}', category='danger')

    return render_template("customersignup.html",form=form)

def close(order_id):
    order = ConfirmedOrder.query.get(order_id)
    # Ensure the order exists and belongs to the logged-in user
    if order and order.customer_id == current_user.id:
        order.status = 'closed'  # Update the status to 'closed'
        db.session.commit()  # Commit the changes to the database
        flash('Order closed successfully!', 'success')
    else:
        flash('Order not found or you do not have permission to close it.', 'error')


@app.route("/close_order/<int:order_id>", methods=['POST'])
@login_required
def close_order(order_id):
    review_form = ReviewForm()
    order = ConfirmedOrder.query.get(order_id)

    if review_form.validate_on_submit():
        review = Review(
            rating=review_form.rating.data,
            feedback=review_form.feedback.data,
            customer_id=current_user.id,
            professional_id=order.professional_id
        )
        db.session.add(review)
        db.session.commit()
        flash('Your review has been submitted!', 'success')
        close(order_id)  # Close the order after review submission
        return redirect(url_for("home", Customer_id=current_user.id))

    print(review_form.errors)  # Debugging line to check for errors
    return render_template("review.html", form=review_form, order=order)


def confirm_order(booked_order_id):
    # Retrieve the booked order
    booked_order = BookedOrder.query.get(booked_order_id)
    if not booked_order:
        return "Booked order not found."

    customer = Customer.query.get(booked_order.customer_id)
    professionals = professional.query.get(booked_order.professional_id)

    if not customer or not professionals:
        return "Customer or Professional not found."

    # Create a new ConfirmedOrder instance
    confirmed_order = ConfirmedOrder(
        customer_id=customer.id,
        professional_id=professionals.id,
        customer_name=customer.fullname,
        professional_name=professionals.name,
        service=professionals.service,
        customer_address=customer.address,
        customer_pincode=customer.pincode,
        charge=booked_order.charge,
        date=booked_order.date,
        time=booked_order.time
    )
    # Add the confirmed order to the session and commit
    db.session.add(confirmed_order)
    db.session.delete(booked_order)  # Delete the booked order if needed
    db.session.commit()

    return f"Order {confirmed_order.id} confirmed successfully."



@app.route("/confirm_order/<int:booked_order_id>", methods=["POST","GET"])
def confirm_order_route(booked_order_id):
    print(f"Confirming order with ID: {booked_order_id}")
    print("Your message", flush=True)
    message = confirm_order(booked_order_id)
    flash(message, category='success')
    return redirect(url_for("professional1"))

#function
def approve_professional(waiting_list_id):
    # Retrieve the record from WaitingList
    waiting_record = waiting_list.query.get(waiting_list_id)
    service_record = services.query.filter(services.service == waiting_record.service).first()

    if waiting_record:
        # Create a new Professional instance with the data from WaitingList
        new_professional = professional(
            email1=waiting_record.email1,
            name=waiting_record.name,
            password_hash1=waiting_record.password_hash1,
            date_created=waiting_record.date_created,
            description=waiting_record.description,
            service=waiting_record.service,
            experience=waiting_record.experience,
            service_id=service_record.id
        )

        # Add the new Professional to the session
        db.session.add(new_professional)

        # Delete the record from WaitingList
        db.session.delete(waiting_record)

        # Commit both the new Professional record and the deletion
        db.session.commit()

        return f"Professional {new_professional.name} has been approved and added."
    else:
        return "Record not found in Waiting List."

@app.route("/approve/<int:waiting_id>",methods=["POST","GET"])
def approve(waiting_id):
    approve_professional(waiting_id)
    return redirect(url_for("admin"))


@app.route("/admin",methods=["GET","POST"])
def admin():
    form=AdminForm()
    delete_form = DeleteServiceForm()
    customer_delete_form=DeleteCustomerForm()
    professional_delete_form=DeleteProfessionalForm()
    all_customers = Customer.query.all()
    all_professionals = professional.query.all()

    customer_delete_form.Customer_to_delete.choices=[(customer.id,customer.fullname) for customer in all_customers]
    print(all_customers)
    print(customer_delete_form.Customer_to_delete.choices)

    professional_delete_form.Professional_to_delete.choices = [(pro.id, pro.name) for pro in all_professionals]

    delete_form.service_to_delete.choices = [(service.id, service.service) for service in services.query.all()]
    print("Delete Form Choices:", delete_form.service_to_delete.choices)  # Debugging line
    print(delete_form.service_to_delete.data)

    if form.validate_on_submit():
        service1 = services(service=form.service_name.data,base_price=form.base_price.data)
        db.session.add(service1)
        db.session.commit()
        return redirect(url_for("admin"))

    print("Checking delete form submission")  # Debugging line
    if delete_form.validate_on_submit():
        print("Delete form validated")  # Debugging line
        service_id_to_delete = delete_form.service_to_delete.data
        print("Service ID to Delete:", service_id_to_delete)  # Debugging line

        service_to_delete = services.query.get(service_id_to_delete)
        if service_to_delete:
            db.session.delete(service_to_delete)
            db.session.commit()
            print("Service deleted successfully!")  # Debugging line
        else:
            print("Service not found!")  # Debugging line
        return redirect(url_for("admin"))

    if customer_delete_form.validate_on_submit():
        customer_id_to_delete = customer_delete_form.Customer_to_delete.data
        customer_to_delete = Customer.query.get(customer_id_to_delete)
        if customer_to_delete:
            db.session.delete(customer_to_delete)
            db.session.commit()
            print("customer deleted successfully!")  # Debugging line
        else:
            print("customer not found!")  # Debugging line
        return redirect(url_for("admin"))

    if professional_delete_form.validate_on_submit():
        professional_id_to_delete = professional_delete_form.Professional_to_delete.data
        professional_to_delete = professional.query.get(professional_id_to_delete)
        if professional_to_delete:
            db.session.delete(professional_to_delete)
            db.session.commit()
            print("professional deleted successfully!")  # Debugging line
        else:
            print("professional not found!")  # Debugging line
        return redirect(url_for("admin"))

    service = services.query.all()
    waiting_professional = waiting_list.query.all()
    return render_template("admin.html", waiters=waiting_professional, service=service,
                           delete_form=delete_form,form=form,customers=all_customers,customer_delete=customer_delete_form,
                           professional_delete=professional_delete_form,professionals=all_professionals)

@app.route("/home/<int:Customer_id>", methods=['GET', 'POST'])
@login_required
def home(Customer_id):
    service=services.query.all()
    customer_data = Customer.query.filter_by(id=current_user.id).first()
    orders = ConfirmedOrder.query.filter_by(customer_name=current_user.fullname).all()


    return render_template("home.html", customer=customer_data,service=service,orders=orders)


@app.route("/professional1")
@login_required  # Ensure the user is logged in
def professional1():
    if current_user.is_authenticated:
        # Get all booked orders for the logged-in professional
        booked_orders = BookedOrder.query.filter_by(professional_id=current_user.id).all()
        professionals=professional.query.filter_by(id=current_user.id).first()
        # Create a list to hold the data with customer details
        orders_with_customer_details = []
        for order in booked_orders:
            customer = Customer.query.get(order.customer_id)  # Fetch the customer by ID
            orders_with_customer_details.append({
                'order_id': order.id,
                'customer_name': customer.fullname if customer else 'Unknown',
                'address': customer.address if customer else 'N/A',
                'pincode': customer.pincode if customer else 'N/A',
                'date': order.date,
                'time': order.time
            })


        reviews = db.session.query(Review, Customer).join(Customer).filter(Review.professional_id == current_user.id).all()
        print(reviews)
    

        return render_template("professional.html",
                           booked_orders=orders_with_customer_details,
                           professional=professionals,reviews=reviews)


@app.route('/service_details/<int:service_id>')
def service_details(service_id):
    # Get the service details
    service = services.query.get_or_404(service_id)

    # Get the professionals associated with this service
    professionals_list = professional.query.filter_by(service_id=service_id).all()

    return render_template('service_details.html', service=service, professionals=professionals_list)



@app.route("/booking/<int:professional_id>", methods=["GET", "POST"])
@login_required
def booking_page(professional_id):
    pro = professional.query.get_or_404(professional_id)  # Fetch the professional by ID
    form = BookingForm()

    # Fetch the service associated with the professional
    service = services.query.get(pro.service_id)  # Assuming professional has a service_id attribute

    if form.validate_on_submit():
        date = form.date.data
        time = form.time.data
        charge=service.base_price
        # Here you would add logic to save the booking to the database
        # For example, creating a new Booking object and saving it
        booking = BookedOrder(date=date, time=time, charge=charge,professional_id=professional_id, customer_id=current_user.id)
        db.session.add(booking)
        db.session.commit()

        flash('Your booking has been confirmed!', category='success')
        return redirect(url_for("home", Customer_id=current_user.id))

    return render_template("booking_page.html", professional=pro, form=form, service=service, datetime=datetime)



def cancel_order(booked_order_id):
    booked_order=BookedOrder.query.get(booked_order_id)
    db.session.delete(booked_order)
    db.session.commit()





@app.route("/confirm_order/<int:booked_order_id>", methods=["POST", "GET"])
@login_required
def cancel_order_route(booked_order_id):
    cancel_order(booked_order_id)
    return redirect(url_for("professional1"))



@app.route("/logout")
def logout():
    print("Logging out user...") 
    logout_user()  # Log out the user
    session.clear()
    flash("You have been logged out.", category='success')  # Optionally flash a message
    return redirect(url_for("login"))




@app.route('/search', methods=['GET', 'POST'])
def search():
    query = request.args.get('query', '')
    results = []
    
    # Example: Retrieve the current customer ID from session or any other source
    current_customer_id = 1  # Replace with actual logic to get the current customer ID

    if query:
        # Search by name or service
        results = professional.query.filter(
            (professional.name.contains(query)) | 
            (professional.service.contains(query))
        ).all()
    
    return render_template('search.html', results=results, query=query, current_customer_id=current_customer_id)

@app.route('/search_pro', methods=['GET'])
def search_pro():
    query = request.args.get('query', '')
    orders_with_customer_details = []
    
    if query:
        # Fetch booked orders for the current user
        booked_orders = BookedOrder.query.filter_by(professional_id=current_user.id).all()
        for order in booked_orders:
            customer = Customer.query.get(order.customer_id)  # Fetch the customer by ID
            if customer:
                # Convert order.date and order.time to strings if they are datetime objects
                order_date_str = order.date.strftime('%Y-%m-%d') if isinstance(order.date, datetime) else str(order.date)
                order_time_str = order.time.strftime('%H:%M') if isinstance(order.time, datetime) else str(order.time)

                # Safely convert customer fields to strings
                customer_name = str(customer.fullname) if customer.fullname is not None else ''
                customer_address = str(customer.address) if customer.address is not None else ''
                customer_pincode = str(customer.pincode) if customer.pincode is not None else ''

                # Check if the query matches any of the relevant fields
                if (query.lower() in customer_name.lower() or
                    query.lower() in customer_address.lower() or
                    query.lower() in customer_pincode.lower() or
                    query.lower() in order_date_str or
                    query.lower() in order_time_str):
                    
                    orders_with_customer_details.append({
                        'order_id': order.id,
                        'customer_name': customer.fullname,
                        'address': customer.address,
                        'pincode': customer.pincode,
                        'date': order.date,
                        'time': order.time
                    })

    # Render the template with the query and results
    return render_template('search_pro.html', query=query, orders=orders_with_customer_details)

@app.route('/summary')
def summary():
    customer_count = Customer.query.count()
    professional_count = professional.query.count()
    
    # Create Customer vs Professional Chart
    plt.figure(figsize=(8, 5))
    plt.bar(['Customers', 'Professionals'], [customer_count, professional_count], color=['blue', 'orange'])
    plt.title('Number of Customers vs Professionals')
    plt.ylabel('Count')

    # Save the plot to a BytesIO object
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)
    
    # Encode the image to base64
    customer_professional_chart = base64.b64encode(buf.getvalue()).decode('utf-8')

    # Create Services Chart
    services = db.session.query(professional.service, db.func.count(professional.id)).group_by(professional.service).all()
    service_names = [service[0] for service in services]
    service_counts = [service[1] for service in services]
    
    plt.figure(figsize=(10, 6))
    plt.bar(service_names, service_counts, color='green')
    plt.title('Number of Professionals per Service')
    plt.ylabel('Count')
    plt.xticks(rotation=45)
    plt.tight_layout()

    # Save the plot to a BytesIO object
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)

    # Encode the image to base64
    services_chart = base64.b64encode(buf.getvalue()).decode('utf-8')

    return render_template('summary.html', customer_professional_chart=customer_professional_chart, services_chart=services_chart)

@app.route('/summary/<int:customer_id>', endpoint='customer_summary')
def summary_cust(customer_id):
    # Query to count the number of services provided by each professional along with the service name
    results = db.session.query(
        ConfirmedOrder.professional_name,
        ConfirmedOrder.service,  # Assuming there's a service_name field
        db.func.count(ConfirmedOrder.id).label('service_count')
    ).filter(ConfirmedOrder.customer_id == customer_id) \
     .group_by(ConfirmedOrder.professional_name, ConfirmedOrder.service).all()

    # Prepare data for plotting
    professional_service_names = [f"{result.professional_name} - {result.service}" for result in results]
    service_counts = [result.service_count for result in results]

    # Create a bar graph
    plt.figure(figsize=(12, 8))  # Increase the figure size
    plt.bar(professional_service_names, service_counts, color='skyblue')
    plt.xlabel('Professional Name - Service Name', fontsize=12)
    plt.ylabel('Number of Services Provided', fontsize=12)
    plt.title('Number of Services Provided by Each Professional', fontsize=14)
    plt.xticks(rotation=45, ha='right')  # Rotate and align labels to the right

    # Use tight_layout to adjust the padding
    plt.tight_layout()

    # Save the plot to a BytesIO object
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)

    # Encode the image to base64
    plot_url = base64.b64encode(img.getvalue()).decode('utf8')

    # Close the plot to free memory
    plt.close()

    # Render the HTML template with the plot
    return render_template('summary_cust.html', plot_url=plot_url, current_customer_id=customer_id)



@app.route('/summary_pro')
def summary_pro():
    # Query to count the number of services provided to each customer
    results = db.session.query(
        ConfirmedOrder.customer_name,
        db.func.count(ConfirmedOrder.id).label('service_count')
    ).group_by(ConfirmedOrder.customer_name).all()

    # Prepare data for plotting
    customer_names = [result.customer_name for result in results]
    service_counts = [result.service_count for result in results]

    # Create a bar graph
    plt.figure(figsize=(12, 8))  # Increase figure size
    plt.bar(customer_names, service_counts, color='skyblue')
    plt.xlabel('Customer Name', fontsize=12)
    plt.ylabel('Number of Services Provided', fontsize=12)
    plt.title('Number of Services Provided to Each Customer', fontsize=14)
    plt.xticks(rotation=45, ha='right')  # Rotate and align labels to the right

    # Use tight_layout to adjust the padding
    plt.tight_layout()

    # Save the plot to a BytesIO object
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)

    # Encode the image to base64
    plot_url = base64.b64encode(img.getvalue()).decode('utf8')

    # Close the plot to free memory
    plt.close()

    # Render the HTML template with the plot
    return render_template('summary_pro.html', plot_url=plot_url)