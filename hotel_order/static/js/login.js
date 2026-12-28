document.addEventListener('DOMContentLoaded', function() {

    document.getElementById ('admin-login-form')?.addEventListener('submit', async function (e) {
        e.preventDefault()
        
        let data = {}
        let username = document.getElementById('username').value
        let password = document.getElementById('password').value
        data['username'] = username
        data['password'] = password
        
        try {
            const response = await fetch('/auth/token/', {
                method: 'POST',
                headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                body: new URLSearchParams(data),
            })

            const result = await response.json();

            if (!response.ok) {
                console.log('Login failed :', result);
                return
            }

            let isSuperuser = result.is_superuser
            if (isSuperuser) {
                window.location.href = '/admin/employees_listing/'
            }
            

        } catch(error) {
            console.log('error :', error);
        }
        

    })


    document.getElementById('logout-btn')?.addEventListener('click', async function () {
        console.log('hiiii');
        try {
            await fetch('/auth/logout/', {
                method: 'POST',

            })
        } catch (error) {
            console.log('Error :', error);
        } finally {
            window.location.href = '/auth/login/'
        }
        
    })

})