import typer
from app.database import create_db_and_tables, get_session, drop_all
from app.models import User
from fastapi import Depends
from sqlmodel import select, or_
from sqlalchemy.exc import IntegrityError

cli = typer.Typer()

@cli.command()
def initialize():
    with get_session() as db: # Get a connection to the database
        drop_all() # delete all tables
        create_db_and_tables() #recreate all tables
        bob = User('bob', 'bob@mail.com', 'bobpass') # Create a new user (in memory)
        db.add(bob) # Tell the database about this new data
        db.commit() # Tell the database persist the data
        db.refresh(bob) # Update the user (we use this to get the ID from the db)
        print("Database Initialized")

## Added by me
# @cli.command()
# def add_user(username: str, email: str, password: str):
#     with get_session() as db:
#         new_user = User(username, email, password)
#         db.add(new_user)
#         try:
#             db.commit()
#             db.refresh(new_user)
#             print(f"User {username} added successfully.")
#         except IntegrityError:
#             db.rollback()
#             print(f"Error: User with username '{username}' or email '{email}' already exists.")


@cli.command()
def get_user(username:str):
    """
    Retrieves and prints a user by their username.
    Args:
        username: The username of the user to retrieve
    """
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f"User with username {username} not found")
            return
        print(user)
    # The code for task 5.1 goes here. Once implemented, remove the line below that says "pass"
    

@cli.command()
def get_all_users():
    """
    Retrieves and prints all users from the database.
    """
    with get_session() as db:
        all_users = db.exec(select(User)).all()
        if not all_users:
            print("No users found")
        else:
            for user in all_users:
                print(user)
    # The code for task 5.2 goes here. Once implemented, remove the line below that says "pass"
    


@cli.command()
def change_email(username: str, new_email:str):
    """
    Changes the email of a user identified by their username.
    Args:
        username: The username of the user whose email is to be changed
        new_email: The new email address to set
    """
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f"User with username {username} not found")
            return
        user.email = new_email
        db.add(user)
        db.commit()
        print(f"Email for user {username} updated successfully to {new_email}.")
    # The code for task 6 goes here. Once implemented, remove the line below that says "pass"
    

@cli.command()
def create_user(username: str, email: str, password: str):
    """
    Creates a new user with the username, email, and password provided.
    Args:
        username: The desired username for the new user
        email: The email address for the new user
        password: The password for the new user
    """
    with get_session() as db:
        new_user = User(username, email, password)
        try:
            db.add(new_user)
            db.commit()
        except IntegrityError as e:
            db.rollback()
            print(f"Error: User with username '{username}' or email '{email}' already exists.")
        else:
            print(f"User {username} created successfully.See details below")
            print(new_user)


@cli.command()
def delete_user(username: str):
    """
    Deletes a user by their username. 
    Args:
        username: The username of the user to delete
    """
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f"User with username {username} not found")
            return
        db.delete(user)
        db.commit()
        print(f"User {username} deleted successfully.")


#Exercises starting here---

#Partial find by username or email
@cli.command()
def partial_find(part:str):
    """
    Finds a user by partial match in username or email.
    Args: 
        part: Substring to search for in username or email
    """

    with get_session() as db:
        user = db.exec(select(User).where(or_(User.username.contains(part),User.email.contains(part)))).first()
        if not user:
                print(f"No users found with '{part}' in username or email.")
                return
        print(user)

#List users with limit and offset
@cli.command()
def list_users(lim: int=10, off: int=0):
    """
     Lists users from the database using pagination.
     Args:
        limit: Maximum number of users to return (default: 10)
        offset: Number of users to skip before returning results (default: 0)
    """
    with get_session() as db:
        users = db.exec(select(User).offset(off).limit(lim)).all()
        if not users:
            print("No users found in the specified range.")
            return
        for user in users:
            print(user)


#
if __name__ == "__main__":
    cli()