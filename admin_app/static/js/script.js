/*
==========================================================
SmartLab Admin Panel
Main JavaScript
==========================================================
*/


document.addEventListener(
    "DOMContentLoaded",
    function()
    {


        console.log(
            "SmartLab Admin Panel Loaded"
        );



        /*
        ==========================================
        Auto Focus Login Username
        ==========================================
        */


        const username =
            document.querySelector(
                "input[name='username']"
            );


        if(username)
        {
            username.focus();
        }




        /*
        ==========================================
        Flash Message Auto Hide
        ==========================================
        */


        const flash =
            document.querySelector(
                ".flash"
            );


        if(flash)
        {

            setTimeout(
                function()
                {

                    flash.style.transition =
                    "opacity 0.5s";


                    flash.style.opacity =
                    "0";


                    setTimeout(
                        function()
                        {

                            flash.remove();

                        },
                        500
                    );


                },
                3000
            );

        }





        /*
        ==========================================
        Sidebar Active Menu
        ==========================================
        */


        const menuLinks =
            document.querySelectorAll(
                ".sidebar-menu a"
            );


        menuLinks.forEach(
            function(link)
            {


                link.addEventListener(
                    "click",
                    function()
                    {


                        menuLinks.forEach(
                            function(item)
                            {

                                item.classList.remove(
                                    "active"
                                );

                            }
                        );


                        this.classList.add(
                            "active"
                        );


                    }
                );


            }
        );





        /*
        ==========================================
        Button Click Animation
        ==========================================
        */


        const buttons =
            document.querySelectorAll(
                "button,.btn,.logout-btn"
            );


        buttons.forEach(
            function(button)
            {


                button.addEventListener(
                    "mousedown",
                    function()
                    {

                        this.style.transform =
                        "scale(0.96)";

                    }
                );


                button.addEventListener(
                    "mouseup",
                    function()
                    {

                        this.style.transform =
                        "scale(1)";

                    }
                );


                button.addEventListener(
                    "mouseleave",
                    function()
                    {

                        this.style.transform =
                        "scale(1)";

                    }
                );


            }
        );





        /*
        ==========================================
        Confirm Delete Buttons
        ==========================================
        */


        const deleteButtons =
            document.querySelectorAll(
                ".delete-btn"
            );


        deleteButtons.forEach(
            function(button)
            {


                button.addEventListener(
                    "click",
                    function(event)
                    {


                        let confirmDelete =
                            confirm(
                                "Are you sure you want to delete this?"
                            );


                        if(!confirmDelete)
                        {

                            event.preventDefault();

                        }


                    }
                );


            }
        );



    }
);